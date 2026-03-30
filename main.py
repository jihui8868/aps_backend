from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.config import DATABASE_URL  # noqa: F401
from app.core.security import hash_password
from app.database import Base, async_session, engine
from app.models import (  # noqa: F401 – ensure all models are registered
    Dept,
    Device,
    DictItem,
    Order,
    Process,
    ProcessStep,
    Product,
    Role,
    ScheduleHistory,
    User,
)


# ---------------------------------------------------------------------------
# Seed data
# ---------------------------------------------------------------------------

async def _seed(session):
    """Insert preset data if the database is empty."""

    # Check if already seeded (look for admin user)
    result = await session.execute(select(User).limit(1))
    if result.scalar_one_or_none() is not None:
        return

    # --- Roles ---
    roles = [
        Role(code="admin", name="系统管理员", description="拥有系统全部权限", permissions=[
            "dashboard", "device", "product", "process", "order", "schedule",
            "user", "role", "dept", "dict",
        ], user_count=1),
        Role(code="prod_manager", name="生产主管", description="管理生产计划和排程", permissions=[
            "dashboard", "device", "product", "process", "order", "schedule",
        ]),
        Role(code="engineer", name="工艺工程师", description="管理产品工艺和设备", permissions=[
            "dashboard", "device", "product", "process",
        ]),
        Role(code="dispatcher", name="调度员", description="执行排程操作", permissions=[
            "dashboard", "order", "schedule",
        ]),
        Role(code="viewer", name="只读用户", description="仅可查看数据", permissions=[
            "dashboard",
        ]),
    ]
    session.add_all(roles)

    # --- Admin user ---
    admin = User(
        username="admin",
        password_hash=hash_password("123456"),
        real_name="系统管理员",
        role="系统管理员",
        department="总经办",
        status="启用",
    )
    session.add(admin)

    # --- Departments ---
    from uuid_extensions import uuid7

    root_id = str(uuid7())
    depts = [
        Dept(id=root_id, code="CEO", name="总经办", sort=1),
    ]
    child_depts = [
        ("SC", "生产部", 2),
        ("RD", "研发部", 3),
        ("QC", "质量部", 4),
        ("WH", "仓储部", 5),
        ("EHS", "安环部", 6),
        ("HR", "人事行政部", 7),
    ]
    for code, name, sort in child_depts:
        depts.append(Dept(code=code, name=name, parent_id=root_id, sort=sort))
    session.add_all(depts)

    # --- Dict items ---
    dict_data: list[tuple[str, list[tuple[str, str]]]] = [
        ("device_type", [
            ("reactor", "反应釜"), ("heat_exchanger", "换热器"), ("pump", "泵"),
            ("tank", "储罐"), ("tower", "塔器"), ("compressor", "压缩机"),
            ("dryer", "干燥机"), ("filter", "过滤器"), ("other", "其他"),
        ]),
        ("device_status", [
            ("running", "运行中"), ("standby", "待机"),
            ("maintenance", "检修中"), ("disabled", "停用"),
        ]),
        ("product_category", [
            ("alcohol", "醇类"), ("ester", "酯类"), ("ketone", "酮类"),
            ("aldehyde", "醛类"), ("acid", "酸类"), ("inorganic_acid", "无机酸"),
            ("inorganic_base", "无机碱"), ("resin", "树脂类"),
            ("solvent", "溶剂类"), ("other", "其他"),
        ]),
        ("hazard_level", [
            ("A", "甲类"), ("B", "乙类"), ("C", "丙类"), ("D", "丁类"),
        ]),
        ("unit", [
            ("ton", "吨"), ("kg", "千克"), ("liter", "升"), ("m3", "立方米"),
        ]),
        ("process_category", [
            ("synthesis", "合成"), ("esterification", "酯化"), ("polymerization", "聚合"),
            ("oxidation", "氧化"), ("reduction", "还原"), ("cracking", "裂解"),
            ("distillation", "蒸馏"), ("extraction", "萃取"), ("other", "其他"),
        ]),
        ("workshop", [
            ("synthesis", "合成车间"), ("distillation", "精馏车间"),
            ("storage", "储运车间"), ("utility", "公用工程车间"),
            ("packaging", "包装车间"),
        ]),
        ("order_priority", [
            ("high", "高"), ("medium", "中"), ("low", "低"),
        ]),
        ("order_status", [
            ("pending", "待排产"), ("producing", "生产中"),
            ("completed", "已完成"), ("cancelled", "已取消"),
        ]),
    ]
    sort_idx = 0
    items: list[DictItem] = []
    for category, entries in dict_data:
        for i, (key, name) in enumerate(entries):
            items.append(DictItem(key=key, category=category, name=name, sort=i + 1))
    session.add_all(items)

    await session.commit()
    print("Seed data inserted successfully.")


# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Seed data
    async with async_session() as session:
        await _seed(session)
    yield


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(title="APS 化工行业高级计划排程系统", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
from app.api import auth, dept, device, dict_item, order, process, product, role, schedule, user  # noqa: E402

app.include_router(auth.router, prefix="/api")
app.include_router(device.router, prefix="/api")
app.include_router(product.router, prefix="/api")
app.include_router(process.router, prefix="/api")
app.include_router(order.router, prefix="/api")
app.include_router(schedule.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(role.router, prefix="/api")
app.include_router(dept.router, prefix="/api")
app.include_router(dict_item.router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "APS Backend API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
