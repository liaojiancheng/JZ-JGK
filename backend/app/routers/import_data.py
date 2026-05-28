import io, csv, datetime
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import RawExternalItem, MatchResult, ExternalPrice, Material
from app.matching import match_external_to_catalog
from app.alerts_engine import run_alert_engine
from app.auth import get_current_user

router = APIRouter(prefix="/api/import", tags=["import"])


@router.post("/csv")
async def import_csv(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    content = await file.read()
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    cat_result = await db.execute(select(Material))
    catalog = [{"id": m.id, "name": m.name, "cas_no": m.cas_no, "specification": m.specification}
               for m in cat_result.scalars().all()]

    now = datetime.datetime.now().strftime("%Y-%m-%d")
    imported = 0
    matched = 0

    for row in reader:
        raw_name = row.get("name") or row.get("品名") or ""
        platform = row.get("platform") or row.get("平台") or "导入数据"
        price = float(row.get("price") or row.get("价格") or 0)
        cas = row.get("cas") or row.get("CAS号") or None
        spec = row.get("spec") or row.get("规格") or ""

        if not raw_name or not price:
            continue

        item = RawExternalItem(
            raw_name=raw_name.strip(), cas_hint=cas,
            raw_spec=spec.strip(), platform=platform,
            price=price, fetch_date=now,
        )
        db.add(item)
        await db.flush()
        imported += 1

        candidates = match_external_to_catalog(raw_name, cas or "", spec, catalog)
        if candidates:
            best = candidates[0]
            db.add(MatchResult(
                raw_item_id=item.id, material_id=best["material_id"],
                match_score=best["score"], match_method=best["method"],
                matched_at=now,
            ))
            unit = best["specification"].split("/")[-1] if "/" in best["specification"] else "个"
            db.add(ExternalPrice(
                material_id=best["material_id"], platform=platform,
                price=price, unit=unit, fetch_date=now, source_type="导入数据",
            ))
            item.match_status = "matched"
            matched += 1

    await db.commit()
    alerts = await run_alert_engine(db)
    new_alerts = sum(1 for a in alerts if a["severity"] == "high")

    return {
        "imported": imported, "matched": matched,
        "unmatched": imported - matched, "new_alerts": new_alerts,
    }
