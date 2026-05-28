import json, datetime
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import RawMaterialIndex, CostModel, Material
from app.auth import get_current_user, require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/raw-materials")
async def list_raw(user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RawMaterialIndex).order_by(RawMaterialIndex.id))
    return [{"id": r.id, "name": r.name, "unit": r.unit,
             "base_price": r.base_price, "current_price": r.current_price,
             "trend": r.trend, "update_date": r.update_date}
            for r in result.scalars().all()]


@router.post("/raw-materials")
async def save_raw(data: dict, user: dict = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    if data.get("id"):
        result = await db.execute(
            select(RawMaterialIndex).where(RawMaterialIndex.id == data["id"])
        )
        raw = result.scalar_one_or_none()
        if raw:
            raw.name = data["name"]
            raw.unit = data["unit"]
            raw.base_price = data["base_price"]
            raw.current_price = data["current_price"]
            raw.trend = data.get("trend", "stable")
    else:
        db.add(RawMaterialIndex(
            name=data["name"], unit=data["unit"],
            base_price=data["base_price"], current_price=data["current_price"],
            trend=data.get("trend", "stable"),
            update_date=datetime.datetime.now().strftime("%Y-%m-%d"),
        ))
    await db.commit()
    return {"status": "ok"}


@router.delete("/raw-materials/{item_id}")
async def delete_raw(item_id: int, user: dict = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RawMaterialIndex).where(RawMaterialIndex.id == item_id))
    raw = result.scalar_one_or_none()
    if raw:
        await db.delete(raw)
        await db.commit()
    return {"status": "ok"}


@router.get("/cost-models")
async def list_cost_models(user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CostModel, Material.name).join(Material, CostModel.material_id == Material.id)
        .order_by(CostModel.material_id)
    )
    return [
        {"id": r[0].id, "material_id": r[0].material_id, "material_name": r[1],
         "formula": json.loads(r[0].formula_json), "fixed_cost": r[0].fixed_cost}
        for r in result.all()
    ]


@router.post("/cost-models")
async def save_cost(data: dict, user: dict = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CostModel).where(CostModel.material_id == data["material_id"])
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.formula_json = json.dumps(data["formula"], ensure_ascii=False)
        existing.fixed_cost = data["fixed_cost"]
    else:
        db.add(CostModel(
            material_id=data["material_id"],
            formula_json=json.dumps(data["formula"], ensure_ascii=False),
            fixed_cost=data["fixed_cost"],
        ))
    await db.commit()
    return {"status": "ok"}


@router.delete("/cost-models/{model_id}")
async def delete_cost(model_id: int, user: dict = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CostModel).where(CostModel.id == model_id))
    model = result.scalar_one_or_none()
    if model:
        await db.delete(model)
        await db.commit()
    return {"status": "ok"}


@router.get("/materials")
async def list_materials(user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Material).order_by(Material.id))
    return [{"id": m.id, "name": m.name, "cas_no": m.cas_no,
             "specification": m.specification, "hazard_class": m.hazard_class}
            for m in result.scalars().all()]
