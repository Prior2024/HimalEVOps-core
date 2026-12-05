from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.errors.router import router as errors_router
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HimalEVOps Core API",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "https://himalevops.vercel.app",
        "https://himal-ev-ops-web.vercel.app" # Just in case you use the old URL
    ],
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