"""价格指数 & 核价模型"""
import json
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import RawMaterialIndex, CostModel, Material


async def calculate_reasonable_price(db: AsyncSession, material_id: int):
    result = await db.execute(
        select(CostModel).where(CostModel.material_id == material_id)
    )
    model = result.scalar_one_or_none()
    if not model:
        return None

    formula = json.loads(model.formula_json)
    fixed = model.fixed_cost
    raw_cost = 0.0
    raw_details = []

    for item in formula:
        result = await db.execute(
            select(RawMaterialIndex).where(RawMaterialIndex.name == item["raw"])
        )
        raw = result.scalar_one_or_none()
        if raw:
            contribution = raw.current_price * item["coeff"]
            raw_cost += contribution
            raw_details.append({
                "name": raw.name, "unit": raw.unit,
                "base_price": raw.base_price, "current_price": raw.current_price,
                "trend": raw.trend, "coefficient": item["coeff"],
                "contribution": round(contribution, 2),
            })

    reasonable = round(raw_cost + fixed, 2)
    range_low = round(reasonable * 0.88, 2)
    range_high = round(reasonable * 1.15, 2)
    alert_high = round(reasonable * 1.35, 2)

    parts = [f"{d['name']}({d['current_price']})x{d['coefficient']}" for d in raw_details]
    formula_desc = " + ".join(parts) + f" + 加工费({fixed})"

    return {
        "material_id": material_id,
        "reasonable_price": reasonable,
        "range_low": range_low, "range_high": range_high, "alert_high": alert_high,
        "fixed_cost": fixed, "raw_materials": raw_details, "formula_desc": formula_desc,
    }


async def get_material_with_cost(db: AsyncSession, material_id: int):
    result = await db.execute(select(Material).where(Material.id == material_id))
    material = result.scalar_one_or_none()
    if not material:
        return None
    return material
