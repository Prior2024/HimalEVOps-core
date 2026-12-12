from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from pydantic import BaseModel
import os

from app.auth.database import get_db
from app.auth.models import Employee
from app.auth.security import verify_password, create_access_token, get_password_hash

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")
JWT_SECRET = os.getenv("JWT_SECRET", "fallback")

# --- HELPER: Get Current User from Token ---
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = db.query(Employee).filter(Employee.email == email).first()
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# --- MODELS ---
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "agent"

class UpdateUserRequest(BaseModel):
    full_name: str
    role: str
    is_active: bool
    password: str | None = None  # Optional password reset

# --- LOGIN ---
@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(Employee).filter(Employee.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    access_token = create_access_token(data={"sub": user.email, "role": user.role, "name": user.full_name})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"name": user.full_name, "role": user.role, "email": user.email}
    }

# --- LIST USERS (Admin Only) ---
@router.get("/users")
def get_users(current_user: Employee = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can view users")
    users = db.query(Employee).all()
    return [
        {"id": u.id, "full_name": u.full_name, "email": u.email, "role": u.role, "is_active": u.is_active}
        for u in users
    ]

# --- CREATE USER (Admin Only) ---
@router.post("/register")
def register(request: RegisterRequest, current_user: Employee = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can create users")
    if db.query(Employee).filter(Employee.email == request.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    new_employee = Employee(
        email=request.email,
        hashed_password=get_password_hash(request.password),
        full_name=request.full_name,
        role=request.role
    )
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    return {"message": "Employee created successfully", "email": new_employee.email}

# --- UPDATE USER (Admin Only) - SINGLE version, with password reset ---
@router.put("/users/{user_id}")
def update_user(user_id: int, request: UpdateUserRequest, current_user: Employee = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can update users")

    user = db.query(Employee).filter(Employee.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.full_name = request.full_name
    user.role = request.role
    user.is_active = request.is_active

    if request.password:
        user.hashed_password = get_password_hash(request.password)

    db.commit()
    return {"message": "User updated successfully"}

# --- DELETE USER (Admin Only) ---
@router.delete("/users/{user_id}")
def delete_user(user_id: int, current_user: Employee = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can delete users")

    user = db.query(Employee).filter(Employee.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Safety: don't let admin delete themselves
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")

    db.delete(user)
    db.commit()
    return {"message": "User deleted successfully"}