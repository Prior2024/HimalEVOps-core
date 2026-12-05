from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.errors.router import router as errors_router
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

# 1. Create tables FIRST
Base.metadata.create_all(bind=engine)

# 2. Define the App
app = FastAPI(
    title="HimalEVOps Core API",
    version="1.0.0"
)

# 3. Add CORS Middleware BEFORE including routers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Temporary: Allow everything to test
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Include routers AFTER CORS
app.include_router(errors_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"status": "online"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}