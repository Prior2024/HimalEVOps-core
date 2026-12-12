from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.errors.router import router as errors_router
from app.errors.ai_router import router as ai_router  # <-- Add this
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

# 1. Create tables
Base.metadata.create_all(bind=engine)

# 2. Define the App FIRST
app = FastAPI(title="HimalEVOps Core API")

# 3. Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://himalevops.vercel.app", "http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Include ALL routers
app.include_router(errors_router)
app.include_router(auth_router)
app.include_router(ai_router)  # <-- Add this

@app.get("/")
def read_root():
    return {"status": "online"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}