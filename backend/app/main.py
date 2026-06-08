
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from app.config   import settings
from app.database import engine, test_connection
import app.models

from app.routers.auth       import router as auth_router
from app.routers.categories import router as category_router
from app.routers.expense    import router as expense_router
from app.routers.budget     import router as budget_router
from app.routers.report     import router as report_router

app = FastAPI(title=settings.APP_NAME, version="1.0.0", docs_url="/docs", redoc_url="/redoc")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(category_router)
app.include_router(expense_router)
app.include_router(budget_router)
app.include_router(report_router)

# ── Static / Frontend ─────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")

@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "app": settings.APP_NAME, "db_host": settings.DB_HOST}

# ── Demo data endpoints (work WITHOUT database) ───────────────
@app.get("/api/demo/summary", include_in_schema=False)
def demo_summary():
    return {"income": 55000.00, "expense": 28450.00, "balance": 26550.00}

@app.get("/api/demo/categories", include_in_schema=False)
def demo_categories():
    return [
        {"name":"Food & Dining",  "color":"#ff6a9b","icon":"","total":8200},
        {"name":"Transport",      "color":"#7c6aff","icon":"","total":4500},
        {"name":"Shopping",       "color":"#ffb347","icon":"","total":6800},
        {"name":"Utilities",      "color":"#2ecc8a","icon":"","total":3200},
        {"name":"Entertainment",  "color":"#00bcd4","icon":"","total":2750},
        {"name":"Health",         "color":"#ff5c7a","icon":"","total":3000},
    ]

@app.get("/api/demo/transactions", include_in_schema=False)
def demo_transactions():
    return {"items":[
        {"id":1,"title":"Monthly Salary",    "amount":55000,"type":"income", "date":"2025-06-01","category_name":"Salary",        "category_icon":"💰","category_color":"#2ecc8a","note":"June salary"},
        {"id":2,"title":"House Rent",        "amount":10000,"type":"expense","date":"2025-06-02","category_name":"Housing",        "category_icon":"🏠","category_color":"#ff5c7a","note":"June rent"},
        {"id":3,"title":"Grocery Shopping",  "amount":3200, "type":"expense","date":"2025-06-03","category_name":"Food & Dining",  "category_icon":"🍔","category_color":"#ff6a9b","note":"BigBazaar"},
        {"id":4,"title":"Ola Cab",           "amount":450,  "type":"expense","date":"2025-06-04","category_name":"Transport",      "category_icon":"🚗","category_color":"#7c6aff","note":"Office commute"},
        {"id":5,"title":"Netflix",           "amount":649,  "type":"expense","date":"2025-06-05","category_name":"Entertainment",  "category_icon":"🎬","category_color":"#00bcd4","note":"Monthly sub"},
        {"id":6,"title":"Electricity Bill",  "amount":1800, "type":"expense","date":"2025-06-06","category_name":"Utilities",      "category_icon":"💡","category_color":"#2ecc8a","note":"TSPDCL"},
        {"id":7,"title":"Amazon Order",      "amount":2499, "type":"expense","date":"2025-06-07","category_name":"Shopping",       "category_icon":"🛍️","category_color":"#ffb347","note":"Shoes"},
        {"id":8,"title":"Doctor Visit",      "amount":800,  "type":"expense","date":"2025-06-08","category_name":"Health",         "category_icon":"💊","category_color":"#ff5c7a","note":"Checkup"},
        {"id":9,"title":"Freelance Project", "amount":12000,"type":"income", "date":"2025-06-10","category_name":"Freelance",      "category_icon":"💻","category_color":"#7c6aff","note":"Web project"},
        {"id":10,"title":"Restaurant Dinner","amount":1850, "type":"expense","date":"2025-06-11","category_name":"Food & Dining",  "category_icon":"🍔","category_color":"#ff6a9b","note":"Family dinner"},
    ],"total":10,"page":1,"limit":15,"pages":1}

@app.get("/api/demo/yearly", include_in_schema=False)
def demo_yearly():
    return {
        "months":["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],
        "income": [48000,50000,52000,49000,55000,67000,0,0,0,0,0,0],
        "expense":[32000,28000,35000,30000,31000,28450,0,0,0,0,0,0],
        "savings":[16000,22000,17000,19000,24000,38550,0,0,0,0,0,0],
    }

# ── Startup ───────────────────────────────────────────────────
@app.on_event("startup")
def startup():
    try:
        test_connection()
        from app.database import Base
        Base.metadata.create_all(bind=engine)
        print(" YugabyteDB connected and tables ready")
    except Exception as e:
        print(f"  DB not connected: {e}")
        print(" Demo mode active — UI will show sample data")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
