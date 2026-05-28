"""预警引擎"""
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Material, InternalPrice, ExternalPrice
from app.pricing import calculate_reasonable_price


async def run_alert_engine(db: AsyncSession) -> list:
    alerts = []
    result = await db.execute(select(Material))
    materials = result.scalars().all()

    for m in materials:
        mid = m.id

        # 1. 供应商集中度
        sup_result = await db.execute(
            select(InternalPrice.supplier, func.count().label("cnt"))
            .where(InternalPrice.material_id == mid)
            .group_by(InternalPrice.supplier)
            .order_by(desc("cnt"))
        )
        suppliers = sup_result.all()
        if suppliers and len(suppliers) >= 2:
            total = sum(s[1] for s in suppliers)
            top_pct = suppliers[0][1] / total
            if top_pct > 0.6:
                alerts.append({
                    "material_id": mid, "material_name": m.name,
                    "rule": "供应商集中度", "severity": "medium",
                    "detail": f"「{suppliers[0][0]}」占比 {top_pct:.0%}，建议引入备选供应商",
                    "suggestion": "增加至少1家合格供应商，进行价格试单比对",
                })

        # 2. 近期跳涨
        price_result = await db.execute(
            select(InternalPrice).where(InternalPrice.material_id == mid)
            .order_by(desc(InternalPrice.purchase_date)).limit(2)
        )
        recent = price_result.scalars().all()
        if len(recent) == 2:
            jump = (recent[0].price - recent[1].price) / recent[1].price
            if jump > 0.25:
                alerts.append({
                    "material_id": mid, "material_name": m.name,
                    "rule": "近期跳涨", "severity": "high",
                    "detail": f"最近采购 ¥{recent[0].price}→较前次跳涨 {jump:.0%}",
                    "suggestion": "核查市场行情，暂停采购并发函问询",
                })

        # 3. 价格背离
        cost = await calculate_reasonable_price(db, mid)
        if cost:
            ext_result = await db.execute(
                select(func.avg(ExternalPrice.price))
                .where(ExternalPrice.material_id == mid)
            )
            ext_avg = ext_result.scalar()
            if ext_avg:
                if ext_avg < cost["range_low"]:
                    alerts.append({
                        "material_id": mid, "material_name": m.name,
                        "rule": "价格背离（偏低）", "severity": "medium",
                        "detail": f"外部均价 ¥{ext_avg:.0f} < 合理下限 ¥{cost['range_low']:.0f}",
                        "suggestion": "要求提供检测报告，核对批次信息",
                    })
                elif ext_avg > cost["alert_high"]:
                    alerts.append({
                        "material_id": mid, "material_name": m.name,
                        "rule": "价格背离（偏高）", "severity": "high",
                        "detail": f"外部均价 ¥{ext_avg:.0f} > 异常线 ¥{cost['alert_high']:.0f}",
                        "suggestion": "暂停采购，寻找替代供应商",
                    })

        # 4. 合规风险
        if "剧毒" in (m.hazard_class or "") or "易制" in (m.hazard_class or ""):
            qualified = any(s[0] in ["国药集团", "上海麦克林"] for s in suppliers) if suppliers else False
            if not qualified:
                alerts.append({
                    "material_id": mid, "material_name": m.name,
                    "rule": "合规风险", "severity": "high",
                    "detail": f"「{m.name}」为 {m.hazard_class}，缺少资质供应商",
                    "suggestion": "优先选择具备特种化学品经营许可证的供应商",
                })

    severity_order = {"high": 0, "medium": 1, "low": 2}
    alerts.sort(key=lambda a: severity_order.get(a["severity"], 3))
    return alerts
