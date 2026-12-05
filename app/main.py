import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.errors.router import router as errors_router
from app.auth.router import router as auth_router
from app.auth.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HimalEVOps Core API",
    version="1.0.0"
)

# 1. Explicitly define allowed origins (No wildcards)
origins = [
    "https://himalevops.vercel.app",
    "https://himal-ev-ops-web.vercel.app",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# 2. Add CORS Middleware (must be before routers)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,  # We are not using cookies, so this avoids the wildcard conflict
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# 3. Custom Middleware to catch OPTIONS requests (Fallback)
# This ensures even if the proxy misses the CORS middleware, the preflight request gets a valid response.
@app.middleware("http")
async def add_cors_header(request: Request, call_next):
    if request.method == "OPTIONS":
        return JSONResponse(
            content={},
            headers={
                "Access-Control-Allow-Origin": request.headers.get("origin", "*"),
                "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH",
                "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept, X-Requested-With",
                "Access-Control-Allow-Credentials": "true",
            }
        )
    response = await call_next(request)
    return response

# 4. Include routers
app.include_router(errors_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"status": "online"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}