from sqlalchemy import Column, Integer, String, Boolean
from app.auth.database import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, default="agent") # "admin" or "agent"
    is_active = Column(Boolean, default=True)