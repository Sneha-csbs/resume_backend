from fastapi import APIRouter, HTTPException, status
from schemas import UserCreate, Token
from datetime import timedelta
import hashlib
import jwt

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Simple in-memory user storage for testing
users_db = {}
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"

@router.post("/register")
def register_user(user_data: UserCreate):
    if user_data.email in users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password
    hashed_password = hashlib.sha256(user_data.password.encode()).hexdigest()
    
    users_db[user_data.email] = {
        "email": user_data.email,
        "hashed_password": hashed_password,
        "full_name": user_data.full_name
    }
    
    return {
        "id": len(users_db),
        "email": user_data.email,
        "full_name": user_data.full_name,
        "created_at": "2024-01-01T00:00:00Z"
    }

@router.post("/login", response_model=Token)
def login_user(email: str, password: str):
    if email not in users_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    user = users_db[email]
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    if user["hashed_password"] != hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create token
    token_data = {"sub": email}
    access_token = jwt.encode(token_data, SECRET_KEY, algorithm="HS256")
    
    return {"access_token": access_token, "token_type": "bearer"}