from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.errors.router import router as errors_router
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HimalEVOps Core API",
    version="1.0.0"
)

# CRITICAL FIX: Explicitly list your frontend URL, do NOT use "*" with credentials
origins = [
    "https://himalevops.vercel.app",
    "https://himal-ev-ops-web.vercel.app",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins, # Use the explicit list
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(errors_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"status": "online"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}