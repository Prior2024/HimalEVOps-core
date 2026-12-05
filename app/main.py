from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.errors.router import router as errors_router
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HimalEVOps Core API")

# Use explicit origins, NOT "*". allow_credentials MUST be False.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://himalevops.vercel.app", "http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(errors_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"status": "online"}