"""种子数据：18种物资 + 内部/外部价格 + 12项原料指数 + 18套核价模型 + 20条原始数据"""
import asyncio, json, random, datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import DATABASE_URL
from app.models import Base, Material, InternalPrice, ExternalPrice, RawMaterialIndex
from app.models import RawMaterialHistory, CostModel, RawExternalItem, User
from app.auth import hash_password


PRODUCTS = [
    ("硫酸", "7664-93-9", "AR 500ml/瓶", "瓶", "腐蚀品"),
    ("盐酸", "7647-01-0", "AR 500ml/瓶", "瓶", "腐蚀品"),
    ("硝酸", "7697-37-2", "AR 500ml/瓶", "瓶", "腐蚀品/氧化剂"),
    ("氢氟酸", "7664-39-3", "AR 500ml/瓶", "瓶", "剧毒品/腐蚀品"),
    ("甲醇", "67-56-1", "HPLC 4L/瓶", "瓶", "易燃液体/有毒"),
    ("丙酮", "67-64-1", "AR 500ml/瓶", "瓶", "易燃液体"),
    ("甲苯", "108-88-3", "AR 500ml/瓶", "瓶", "易燃液体"),
    ("过氧化氢", "7722-84-1", "30% AR 500ml/瓶", "瓶", "氧化剂/腐蚀品"),
    ("氨水", "1336-21-6", "AR 500ml/瓶", "瓶", "腐蚀品"),
    ("高锰酸钾", "7722-64-7", "AR 500g/瓶", "瓶", "氧化剂"),
    ("氢氧化钠", "1310-73-2", "AR 500g/瓶", "瓶", "腐蚀品"),
    ("二氯甲烷", "75-09-2", "HPLC 4L/瓶", "瓶", "有害"),
    ("乙腈", "75-05-8", "HPLC 4L/瓶", "瓶", "易燃液体/有毒"),
    ("正己烷", "110-54-3", "AR 500ml/瓶", "瓶", "易燃液体/有害"),
    ("异丙醇", "67-63-0", "AR 500ml/瓶", "瓶", "易燃液体"),
    ("A4打印纸", None, "70g 500张/包", "包", "办公耗材"),
    ("离心管", None, "15ml 50支/包", "包", "实验耗材"),
    ("乳胶手套", None, "中号 100只/盒", "盒", "劳保用品"),
]

RAW_MATERIALS = [
    ("硫磺", "元/吨", 1200, 1380, "up"),
    ("天然气", "元/千立方", 3200, 2950, "down"),
    ("纯碱", "元/吨", 1800, 2150, "up"),
    ("丙烯", "元/吨", 7200, 7800, "up"),
    ("原油(WTI)", "美元/桶", 68, 72, "up"),
    ("液氨", "元/吨", 3500, 3850, "up"),
    ("萤石", "元/吨", 2800, 2950, "up"),
    ("锰矿", "元/吨", 4500, 4300, "down"),
    ("电力(工业)", "元/千度", 650, 680, "up"),
    ("木浆", "元/吨", 5200, 5600, "up"),
    ("PP塑料颗粒", "元/吨", 8500, 8200, "down"),
    ("天然橡胶", "元/吨", 12800, 13500, "up"),
]

COST_MODELS = {
    1:  ("硫酸", [{"raw": "硫磺", "coeff": 0.007}], 15),
    2:  ("盐酸", [{"raw": "纯碱", "coeff": 0.004}, {"raw": "电力(工业)", "coeff": 0.006}], 18),
    3:  ("硝酸", [{"raw": "液氨", "coeff": 0.004}, {"raw": "电力(工业)", "coeff": 0.005}], 25),
    4:  ("氢氟酸", [{"raw": "萤石", "coeff": 0.007}, {"raw": "电力(工业)", "coeff": 0.008}], 28),
    5:  ("甲醇", [{"raw": "天然气", "coeff": 0.005}], 38),
    6:  ("丙酮", [{"raw": "丙烯", "coeff": 0.003}], 48),
    7:  ("甲苯", [{"raw": "原油(WTI)", "coeff": 0.25}], 42),
    8:  ("过氧化氢", [{"raw": "电力(工业)", "coeff": 0.06}], 75),
    9:  ("氨水", [{"raw": "液氨", "coeff": 0.005}], 120),
    10: ("高锰酸钾", [{"raw": "锰矿", "coeff": 0.02}], 160),
    11: ("氢氧化钠", [{"raw": "纯碱", "coeff": 0.008}, {"raw": "电力(工业)", "coeff": 0.06}], 180),
    12: ("二氯甲烷", [{"raw": "天然气", "coeff": 0.015}, {"raw": "电力(工业)", "coeff": 0.05}], 260),
    13: ("乙腈", [{"raw": "丙烯", "coeff": 0.008}, {"raw": "液氨", "coeff": 0.02}], 350),
    14: ("正己烷", [{"raw": "原油(WTI)", "coeff": 2.5}], 430),
    15: ("异丙醇", [{"raw": "丙烯", "coeff": 0.015}], 680),
    16: ("A4打印纸", [{"raw": "木浆", "coeff": 0.003}], 5),
    17: ("离心管", [{"raw": "PP塑料颗粒", "coeff": 0.001}], 8),
    18: ("乳胶手套", [{"raw": "天然橡胶", "coeff": 0.002}], 25),
}

RAW_EXTERNAL = [
    ("浓硫酸 分析纯 AR 500ml/瓶", "7664-93-9", "500ml/瓶", "喀斯玛商城", 28.5),
    ("Sulfuric Acid, 98%, AR grade, 500mL", None, "500mL", "Sigma-Aldrich", 95.0),
    ("盐酸 AR 500ml", "7647-01-0", "500ml/瓶", "锐竞平台", 22.5),
    ("Hydrochloric Acid, 37%, 500mL/bottle", None, "500mL", "Sigma-Aldrich", 88.0),
    ("硝酸 优级纯 GR 500ml", "7697-37-2", "500ml", "麦克林官网", 35.0),
    ("甲醇 HPLC级 4升/瓶", "67-56-1", "4L/瓶", "麦克林官网", 55.0),
    ("Methyl Alcohol, HPLC grade, 4L", None, "4L/瓶", "Sigma-Aldrich", 160.0),
    ("丙酮 分析纯 AR 500mL", "67-64-1", "500mL", "锐竞平台", 58.0),
    ("双氧水 30% AR 500ml", "7722-84-1", "500ml/瓶", "阿拉丁旗舰店", 95.0),
    ("氢氧化钠(粒状) 分析纯 500g", "1310-73-2", "500g/瓶", "麦克林官网", 260.0),
    ("乙腈 HPLC 4L", "75-05-8", "4L/瓶", "锐竞平台", 620.0),
    ("二氯甲烷(色谱级) 4L/瓶", "75-09-2", "4L/瓶", "喀斯玛商城", 480.0),
    ("硫酸(分析纯) 500毫升/瓶", None, "500毫升/瓶", "阿拉丁旗舰店", 26.8),
    ("浓盐酸 分析纯 500毫升", None, "500毫升", "阿拉丁旗舰店", 21.0),
    ("色谱纯甲醇 4L", None, "4L", "喀斯玛商城", 52.0),
    ("Acetone, AR grade, 500ml/bottle", None, "500ml", "Sigma-Aldrich", 75.0),
    ("Hydrogen Peroxide 30%, 500mL", None, "500mL", "Sigma-Aldrich", 180.0),
    ("Sodium Hydroxide pellets, AR, 500g", None, "500g", "Sigma-Aldrich", 450.0),
    ("Acetonitrile, HPLC grade, 4L", None, "4L", "Sigma-Aldrich", 1150.0),
    ("Nitric Acid, 65%, 500ml", None, "500ml", "Sigma-Aldrich", 72.0),
]

SUPPLIERS = ["国药集团", "上海麦克林", "阿拉丁试剂", "北京益利", "深圳铭科"]
PLATFORMS = ["喀斯玛商城", "锐竞平台", "麦克林官网", "阿拉丁旗舰店", "Sigma-Aldrich"]
BASE_PRICES = [18, 22, 28, 35, 45, 55, 65, 85, 120, 180, 240, 320, 450, 680, 890, 22, 35, 45]


async def seed():
    engine = create_async_engine(DATABASE_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session() as db:
        # 1. 物资
        for i, (name, cas, spec, unit, hazard) in enumerate(PRODUCTS, 1):
            db.add(Material(id=i, name=name, cas_no=cas, specification=spec, unit=unit, hazard_class=hazard))

        # 2. 原料指数
        for name, unit, base, current, trend in RAW_MATERIALS:
            db.add(RawMaterialIndex(name=name, unit=unit, base_price=base, current_price=current, trend=trend,
                                    update_date="2026-05-28"))

        # 3. 原料历史走势
        raw_result = await db.execute(select(RawMaterialIndex).order_by(RawMaterialIndex.id))
        raw_items = raw_result.scalars().all()
        now = datetime.date(2026, 5, 28)
        for raw in raw_items:
            for m in range(12):
                mon = now - datetime.timedelta(days=30 * (11 - m))
                if raw.trend == "up":
                    factor = 0.85 + m * 0.027 + random.uniform(-0.03, 0.03)
                else:
                    factor = 1.10 - m * 0.018 + random.uniform(-0.03, 0.03)
                db.add(RawMaterialHistory(
                    raw_id=raw.id, price=round(raw.base_price * factor, 2),
                    record_date=mon.strftime("%Y-%m-%d"),
                ))

        # 4. 核价模型
        for mat_id, (_, formula, fixed) in COST_MODELS.items():
            db.add(CostModel(material_id=mat_id, formula_json=json.dumps(formula, ensure_ascii=False), fixed_cost=fixed))

        # 5. 内部采购价格
        base_date = datetime.date(2025, 1, 1)
        for i in range(1, 19):
            bp = BASE_PRICES[i - 1]
            for j in range(random.randint(3, 5)):
                pd_ = base_date + datetime.timedelta(days=random.randint(0, 500))
                db.add(InternalPrice(
                    material_id=i, supplier=random.choice(SUPPLIERS),
                    price=round(bp * random.uniform(0.9, 1.1), 2),
                    quantity=random.choice([10, 20, 50, 100]),
                    unit=PRODUCTS[i - 1][3],
                    purchase_date=pd_.strftime("%Y-%m-%d"),
                    contract_no=f"HT-{i:03d}-{j:03d}",
                    source=random.choice(["ERP", "合同", "发票", "采购商城"]),
                ))

        # 6. 外部价格
        for i in range(1, 19):
            bp = BASE_PRICES[i - 1]
            for platform in random.sample(PLATFORMS, random.randint(2, 3)):
                price = round(bp * (random.choice([0.5, 1.8, 2.5]) if random.random() < 0.1
                                   else random.uniform(1.08, 1.35)), 2)
                db.add(ExternalPrice(
                    material_id=i, platform=platform, price=price,
                    unit=PRODUCTS[i - 1][3], fetch_date="2026-05-28", source_type="电商平台",
                ))

        # 7. 原始未匹配数据
        for raw_name, cas, spec, platform, price in RAW_EXTERNAL:
            db.add(RawExternalItem(
                raw_name=raw_name, cas_hint=cas, raw_spec=spec,
                platform=platform, price=price, fetch_date="2026-05-28",
            ))

        # 8. 默认管理员
        db.add(User(username="admin", password_hash=hash_password("admin123"), role="admin"))

        await db.commit()

    print("种子数据生成完成！")
    print(f"  物资: {len(PRODUCTS)} 种")
    print(f"  原料指数: {len(RAW_MATERIALS)} 项")
    print(f"  核价模型: {len(COST_MODELS)} 套")
    print(f"  原始数据: {len(RAW_EXTERNAL)} 条")
    print(f"  默认管理员: admin / admin123")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
