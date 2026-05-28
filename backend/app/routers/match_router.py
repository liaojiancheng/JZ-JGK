import datetime
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import RawExternalItem, MatchResult, Material, ExternalPrice
from app.matching import match_external_to_catalog
from app.ai_matcher import ai_match

router = APIRouter(prefix="/api/match", tags=["match"])


@router.get("/raw-items")
async def list_raw_items(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(RawExternalItem).order_by(RawExternalItem.id)
    )
    items = result.scalars().all()
    data = []
    for item in items:
        mr_result = await db.execute(
            select(MatchResult).where(MatchResult.raw_item_id == item.id)
        )
        match = mr_result.scalar_one_or_none()
        entry = {
            "id": item.id, "raw_name": item.raw_name, "cas_hint": item.cas_hint,
            "raw_spec": item.raw_spec, "platform": item.platform,
            "price": item.price, "fetch_date": item.fetch_date,
            "match_status": item.match_status,
        }
        if match:
            entry["matched_to"] = match.material_id
            entry["match_score"] = match.match_score
            entry["match_method"] = match.match_method
        data.append(entry)
    return data


@router.post("/run")
async def run_matching(db: AsyncSession = Depends(get_db)):
    raw_result = await db.execute(
        select(RawExternalItem).where(RawExternalItem.match_status == "pending")
    )
    raw_items = raw_result.scalars().all()

    cat_result = await db.execute(select(Material))
    catalog = [{"id": m.id, "name": m.name, "cas_no": m.cas_no, "specification": m.specification}
               for m in cat_result.scalars().all()]

    results = []
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for item in raw_items:
        candidates = match_external_to_catalog(
            item.raw_name, item.cas_hint or "", item.raw_spec, catalog
        )
        if candidates:
            best = candidates[0]
            db.add(MatchResult(
                raw_item_id=item.id, material_id=best["material_id"],
                match_score=best["score"], match_method=best["method"],
                matched_at=now,
            ))
            unit = best["specification"].split("/")[-1] if "/" in best["specification"] else "个"
            db.add(ExternalPrice(
                material_id=best["material_id"], platform=item.platform,
                price=item.price, unit=unit, fetch_date=item.fetch_date,
                source_type="外部爬取",
            ))
            item.match_status = "matched"
            results.append({
                "raw_item_id": item.id, "raw_name": item.raw_name,
                "matched_to": best["material_name"],
                "score": best["score"], "method": best["method"],
            })
        else:
            # 规则引擎失败 → AI 兜底
            ai_result = await ai_match(item.raw_name, catalog)
            if ai_result:
                db.add(MatchResult(
                    raw_item_id=item.id, material_id=ai_result["material_id"],
                    match_score=ai_result["score"], match_method=ai_result["method"],
                    matched_at=now,
                ))
                unit = ai_result["specification"].split("/")[-1] if "/" in ai_result["specification"] else "个"
                db.add(ExternalPrice(
                    material_id=ai_result["material_id"], platform=item.platform,
                    price=item.price, unit=unit, fetch_date=item.fetch_date,
                    source_type="外部爬取",
                ))
                item.match_status = "matched"
                results.append({
                    "raw_item_id": item.id, "raw_name": item.raw_name,
                    "matched_to": ai_result["material_name"],
                    "score": ai_result["score"], "method": ai_result["method"],
                })
            else:
                results.append({
                    "raw_item_id": item.id, "raw_name": item.raw_name,
                    "matched_to": None, "score": 0, "method": "无匹配",
                })

    await db.commit()
    return {"total": len(raw_items), "matched": sum(1 for r in results if r["matched_to"]), "results": results}


@router.post("/reset")
async def reset_matching(db: AsyncSession = Depends(get_db)):
    await db.execute(MatchResult.__table__.delete())
    ext_result = await db.execute(
        select(ExternalPrice).where(ExternalPrice.source_type == "外部爬取")
    )
    for ep in ext_result.scalars().all():
        await db.delete(ep)
    raw_result = await db.execute(select(RawExternalItem))
    for item in raw_result.scalars().all():
        item.match_status = "pending"
    await db.commit()
    return {"status": "reset"}
