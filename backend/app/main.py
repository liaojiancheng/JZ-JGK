from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path
from app.database import engine
from app.models import Base
from app.routers import materials, match_router, pricing, alerts, admin, import_data, auth

BASE_DIR = Path(__file__).parent
TEMPLATES_DIR = BASE_DIR / "templates"


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="智能采购价格管控平台", version="1.0.0", lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# API 路由
app.include_router(materials.router)
app.include_router(match_router.router)
app.include_router(pricing.router)
app.include_router(alerts.router)
app.include_router(admin.router)
app.include_router(import_data.router)
app.include_router(auth.router)


# ==================== 页面路由 ====================

@app.get("/login", response_class=HTMLResponse)
async def login_page():
    return (TEMPLATES_DIR / "login.html").read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    token = request.cookies.get("token") or request.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        return RedirectResponse("/login")
    return (TEMPLATES_DIR / "layout.html").read_text(encoding="utf-8")


def _page(filename: str):
    return (TEMPLATES_DIR / filename).read_text(encoding="utf-8")


@app.get("/page/dashboard", response_class=HTMLResponse)
async def page_dashboard(): return _page("pages/dashboard.html")

@app.get("/page/materials", response_class=HTMLResponse)
async def page_materials_list(): return _page("pages/materials/list.html")

@app.get("/page/materials/{id}", response_class=HTMLResponse)
async def page_material_detail(id: int): return _page("pages/materials/detail.html")

@app.get("/page/pricing", response_class=HTMLResponse)
async def page_pricing(): return _page("pages/pricing/index.html")

@app.get("/page/match", response_class=HTMLResponse)
async def page_match(): return _page("pages/match/index.html")

@app.get("/page/alerts", response_class=HTMLResponse)
async def page_alerts(): return _page("pages/alerts.html")

@app.get("/page/import", response_class=HTMLResponse)
async def page_import(): return _page("pages/import.html")

@app.get("/page/raw-materials", response_class=HTMLResponse)
async def page_raw(): return _page("pages/raw_materials.html")

@app.get("/page/users", response_class=HTMLResponse)
async def page_users(): return _page("pages/system/users.html")

@app.get("/page/system", response_class=HTMLResponse)
async def page_system(): return _page("pages/system/config.html")


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}
