from fastapi import FastAPI
from app.errors.router import router as errors_router
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HimalEVOps Core API",
    version="1.0.0"
)

app.include_router(errors_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"status": "online"}