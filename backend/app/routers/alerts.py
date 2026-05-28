from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.alerts_engine import run_alert_engine

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("")
async def get_alerts(db: AsyncSession = Depends(get_db)):
    return await run_alert_engine(db)


@router.get("/summary")
async def alert_summary(db: AsyncSession = Depends(get_db)):
    alerts = await run_alert_engine(db)
    high = sum(1 for a in alerts if a["severity"] == "high")
    medium = sum(1 for a in alerts if a["severity"] == "medium")
    rules = {}
    for a in alerts:
        rules[a["rule"]] = rules.get(a["rule"], 0) + 1
    return {
        "total": len(alerts), "high": high, "medium": medium,
        "by_rule": [{"rule": k, "count": v} for k, v in rules.items()],
        "alerts": alerts,
    }
