from fastapi import FastAPI

app = FastAPI(title="HimalEVOps Core API")

@app.get("/")
def read_root():
    return {"status": "online", "message": "HimalEVOps Backend is running!"}