from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes.api import router
app = FastAPI(title="PSL Players Auction System")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
init_db(); app.include_router(router)
@app.get("/")
def root(): return {"project": "PSL Players Auction System", "docs": "/docs"}
