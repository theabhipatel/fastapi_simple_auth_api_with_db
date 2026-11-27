import os
import jwt

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Depends
from pwdlib import PasswordHash
from pydantic import BaseModel
from uuid import uuid4, UUID
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from sqlalchemy.exc import IntegrityError


load_dotenv()

router = APIRouter(prefix="/auth", tags=["Auth"])

JWT_SECRET=os.environ["JWT_SECRET"]
password_hash = PasswordHash.recommended()

users_db = {}

class RegisterRequest(BaseModel):
    name:str
    email:str
    password:str

class LoginRequest(BaseModel):
    email:str
    password:str

class UserResponse(BaseModel):
    id:UUID
    name:str
    email:str

class RegisterResponse(BaseModel):
     message:str
     user: UserResponse
    

@router.post("/register", status_code=201, response_model=RegisterResponse)
def register(data:RegisterRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.email == data.email).first()

    if user:
        raise HTTPException(409, "Email already registered.")

    new_user = User(
        name=data.name,
        email=data.email,
        password= password_hash.hash(data.password),
    )

    db.add(new_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

    db.refresh(new_user)

    return {
        "message":"User registered successfully.",
        "user": {
            "id": new_user.id,
            "name":new_user.name,
            "email":new_user.email
        }
    }

@router.post("/login")
def login(data:LoginRequest, db:Session = Depends(get_db)):

    user = db.query(User).filter(User.email == data.email).first()

    if not user or not password_hash.verify(data.password, user.password):
        raise HTTPException(401, "Invalid email or password.")

    token = jwt.encode(
        {
            "sub": user.email,
        },
        JWT_SECRET,
    )

    return {
        "access_token":  token
    }