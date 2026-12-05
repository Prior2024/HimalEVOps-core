from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.errors.router import router as errors_router
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HimalEVOps Core API")

# This is a raw ASGI middleware. It intercepts EVERY request before it hits your routes.
@app.middleware("http")
async def force_cors_headers(request: Request, call_next):
    # 1. Handle the browser's preflight check immediately
    if request.method == "OPTIONS":
        response = JSONResponse(content={})
    else:
        # 2. Process the actual request
        response = await call_next(request)
    
    # 3. FORCE the CORS headers onto the response, no matter what
    origin = request.headers.get("origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
    else:
        response.headers["Access-Control-Allow-Origin"] = "*"
        
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Accept, X-Requested-With"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    
    return response

app.include_router(errors_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"status": "online"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}