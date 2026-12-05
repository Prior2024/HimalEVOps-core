from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.auth.database import get_db
from app.auth.models import Employee
from app.auth.security import verify_password, create_access_token
from pydantic import BaseModel

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    # 1. Find the user by email
    user = db.query(Employee).filter(Employee.email == request.email).first()
    
    # 2. Check if user exists and password is correct
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
        
    # 3. Check if user is active
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    # 4. Generate the JWT Token
    access_token = create_access_token(
        data={"sub": user.email, "role": user.role, "name": user.full_name}
    )
    
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "user": {
            "name": user.full_name,
            "role": user.role
        }
    }