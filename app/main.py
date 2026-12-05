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

# --- CORS CONFIGURATION (DEFENSE IN DEPTH) ---

# 1. Define explicit allowed origins
# We include both your Vercel URL and localhost for development
origins = [
    "https://himalevops.vercel.app",
    "https://himal-ev-ops-web.vercel.app",  # In case the old URL is still being used
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# 2. Add CORS Middleware (MUST be added BEFORE routers)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # Explicit list - NO wildcard
    allow_credentials=True,         # Allowed because we use explicit origins
    allow_methods=["*"],            # Allow all methods (GET, POST, OPTIONS, etc.)
    allow_headers=["*"],            # Allow all headers (Authorization, Content-Type, etc.)
    expose_headers=["*"],           # Expose all headers to the browser
    max_age=86400,                  # Cache preflight response for 24 hours
)

# 3. CATCH-ALL OPTIONS HANDLER (Emergency fallback)
# Render's proxy sometimes intercepts OPTIONS requests before FastAPI sees them.
# This handler ensures every OPTIONS request gets the correct CORS headers.
@app.options("/{rest_of_path:path}")
async def preflight_handler(rest_of_path: str, request: Request):
    origin = request.headers.get("origin", "*")
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH",
            "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept, X-Requested-With",
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Max-Age": "86400",
        }
    )

# --- INCLUDE ROUTERS ---
app.include_router(errors_router)
app.include_router(auth_router)

# --- HEALTH CHECK ---
@app.get("/")
def read_root():
    return {"status": "online"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}