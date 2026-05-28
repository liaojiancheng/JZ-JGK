from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import Material, InternalPrice, ExternalPrice, CostModel
from app.pricing import calculate_reasonable_price

router = APIRouter(prefix="/api/materials", tags=["materials"])


@router.get("")
async def list_materials(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Material).order_by(Material.id))
    materials = result.scalars().all()

    data = []
    for m in materials:
        int_agg = await db.execute(
            select(
                func.min(InternalPrice.price).label("min_p"),
                func.max(InternalPrice.price).label("max_p"),
                func.avg(InternalPrice.price).label("avg_p"),
                func.count().label("cnt"),
            ).where(InternalPrice.material_id == m.id)
        )
        ext_agg = await db.execute(
            select(
                func.avg(ExternalPrice.price).label("avg_p"),
                func.count().label("cnt"),
            ).where(ExternalPrice.material_id == m.id)
        )
        ia = int_agg.one()
        ea = ext_agg.one()

        entry = {
            "id": m.id, "name": m.name, "cas_no": m.cas_no,
            "specification": m.specification, "unit": m.unit,
            "hazard_class": m.hazard_class,
            "internal_avg": round(ia.avg_p, 2) if ia.avg_p else 0,
            "external_avg": round(ea.avg_p, 2) if ea.avg_p else 0,
            "internal_count": ia.cnt, "external_count": ea.cnt,
        }

        # 核价区间
        has_model = await db.execute(
            select(CostModel).where(CostModel.material_id == m.id)
        )
        if has_model.scalar_one_or_none():
            cost = await calculate_reasonable_price(db, m.id)
            if cost:
                entry["reasonable_low"] = cost["range_low"]
                entry["reasonable_high"] = cost["range_high"]
                entry["reasonable_price"] = cost["reasonable_price"]
                if entry["external_avg"] > 0:
                    if entry["external_avg"] < cost["range_low"]:
                        entry["price_status"] = "low"
                    elif entry["external_avg"] <= cost["range_high"]:
                        entry["price_status"] = "ok"
                    elif entry["external_avg"] <= cost["alert_high"]:
                        entry["price_status"] = "high"
                    else:
                        entry["price_status"] = "alert"
        data.append(entry)
    return data


@router.get("/{material_id}/detail")
async def material_detail(material_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        return {"error": "not found"}

    int_result = await db.execute(
        select(InternalPrice).where(InternalPrice.material_id == material_id)
        .order_by(InternalPrice.purchase_date.desc())
    )
    internal = [{"id": p.id, "supplier": p.supplier, "price": p.price,
                 "quantity": p.quantity, "purchase_date": p.purchase_date,
                 "contract_no": p.contract_no, "source": p.source}
                for p in int_result.scalars().all()]

    ext_result = await db.execute(
        select(ExternalPrice).where(ExternalPrice.material_id == material_id)
    )
    external = [{"id": p.id, "platform": p.platform, "price": p.price,
                 "fetch_date": p.fetch_date, "source_type": p.source_type}
                for p in ext_result.scalars().all()]

    if external:
        avg = sum(e["price"] for e in external) / len(external)
        for e in external:
            e["anomaly"] = abs(e["price"] - avg) / avg > 0.35 if avg else False

    return {
        "material": {"id": material.id, "name": material.name,
                     "cas_no": material.cas_no, "specification": material.specification,
                     "hazard_class": material.hazard_class},
        "internal_prices": internal,
        "external_prices": external,
    }


@router.get("/{material_id}/trend")
async def material_trend(material_id: int, db: AsyncSession = Depends(get_db)):
    int_result = await db.execute(
        select(InternalPrice).where(InternalPrice.material_id == material_id)
        .order_by(InternalPrice.purchase_date.asc())
    )
    return {
        "internal_trend": [
            {"date": p.purchase_date, "price": p.price, "label": p.supplier}
            for p in int_result.scalars().all()
        ]
    }
