from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import RawMaterialIndex, RawMaterialHistory, ExternalPrice, Material
from app.pricing import calculate_reasonable_price

router = APIRouter(prefix="/api/price-index", tags=["pricing"])


@router.get("")
async def list_indices(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RawMaterialIndex).order_by(RawMaterialIndex.id))
    indices = result.scalars().all()
    return [
        {
            "id": i.id, "name": i.name, "unit": i.unit,
            "base_price": i.base_price, "current_price": i.current_price,
            "trend": i.trend,
            "change_pct": round((i.current_price - i.base_price) / i.base_price * 100, 1),
            "update_date": i.update_date,
        }
        for i in indices
    ]


@router.get("/{material_id}")
async def material_cost(material_id: int, db: AsyncSession = Depends(get_db)):
    cost = await calculate_reasonable_price(db, material_id)
    if not cost:
        return {"error": "无核价模型"}

    mat = await db.execute(select(Material).where(Material.id == material_id))
    material = mat.scalar_one_or_none()

    ext_result = await db.execute(
        select(func.avg(ExternalPrice.price)).where(ExternalPrice.material_id == material_id)
    )
    ext_avg = ext_result.scalar()

    cost["material_name"] = material.name
    cost["specification"] = material.specification
    cost["external_avg"] = round(ext_avg, 2) if ext_avg else 0

    if cost["external_avg"] > 0:
        if cost["external_avg"] < cost["range_low"]:
            cost["price_status"] = "偏低"
            cost["status_color"] = "#1a73e8"
            cost["status_msg"] = f"低于合理价下限 ¥{cost['range_low']}"
        elif cost["external_avg"] <= cost["range_high"]:
            cost["price_status"] = "合理"
            cost["status_color"] = "#00b894"
            cost["status_msg"] = "在合理价格区间内"
        elif cost["external_avg"] <= cost["alert_high"]:
            cost["price_status"] = "偏高"
            cost["status_color"] = "#e17055"
            cost["status_msg"] = f"超出合理上限 ¥{cost['range_high']}"
        else:
            cost["price_status"] = "异常"
            cost["status_color"] = "#d63031"
            cost["status_msg"] = f"严重偏离 ¥{cost['alert_high']}"
    return cost


@router.get("/history/{raw_name}")
async def raw_history(raw_name: str, db: AsyncSession = Depends(get_db)):
    raw_result = await db.execute(
        select(RawMaterialIndex).where(RawMaterialIndex.name == raw_name)
    )
    raw = raw_result.scalar_one_or_none()
    if not raw:
        return {"error": "not found"}

    hist_result = await db.execute(
        select(RawMaterialHistory).where(RawMaterialHistory.raw_id == raw.id)
        .order_by(RawMaterialHistory.record_date.asc())
    )
    history = hist_result.scalars().all()
    return {
        "name": raw.name, "base_price": raw.base_price, "current_price": raw.current_price,
        "history": [{"date": h.record_date, "price": h.price} for h in history],
    }
