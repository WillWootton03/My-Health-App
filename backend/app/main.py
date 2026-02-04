from fastapi import FastAPI, Depends, HTTPException, status, Form
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Used for token access
from datetime import datetime, timedelta, timezone
import jwt
from jwt.exceptions import InvalidTokenError

# Password Hashing / Security
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash

from typing import Annotated
from sqlalchemy import select
from sqlalchemy.orm import Session

# Created Models
from pydantic import BaseModel
from app.models import User
from app.database import Base, engine, SessionLocal

import os

# TEMPORARY allows connections through local host for fast api
origins = [
    "https://localhost:8000",
    "https://localhost:80",
]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Code that runs on app startup"""
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Token access const vars
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
SECRET_KEY = os.environ.get("SECRET_KEY")

# Token Models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: str | None = None

# OAUTH2 Password
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Password hash init
password_hash = PasswordHash.recommended()

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    """Check if user exists in db with email"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNATHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except InvalidTokenError:
        raise credentials_exception
        
    user = get_user(token_data.email)
    if not user:
        raise credentials_exception
    return user

def hash_password(plaintext_password: str):
    """Hashes a plaintext password to be stored in the Users DB"""
    return password_hash.hash(plaintext_password)

def verify_password(plaintext_password: str, hashed_password: str):
    """Verifies that a plaintext_password and hashed_password values match"""
    return password_hash.verify(plaintext_password, hashed_password)

def get_user(email: str, db: Session):
    """Pulls user from AWS DB and returns that user"""
    stmt = select(User).where(User.email == email)    # runs query to search AWS DB on token data
    user = db.execute(stmt).scalar_one_or_none()
    return user

def authenticate_user(email: str, plaintext_password: str):
    """Used to authenticate users for login, and registration checks"""
    user = get_user(email)
    if not user or not verify_password(plaintext_password, user._password_hash):
        raise HTTPException(status_code=401, detail="Incorrect Username or Password")
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """Create an access token"""
    to_encde = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encde.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encde, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

    
@app.post("/register")
def register_user(
    email: str = Form(...),  
    plaintext_password: str = Form(), 
    username: str | None = Form(),
    db: Session = Depends(get_db)
    ):

    user = get_user(email, db)
    if user:
        return {"Success" : False, "message": f'Account Already Registered at {email}'}
    
    new_user = User()
    new_user.email = email
    new_user.username = username
    new_user._password_hash = hash_password(plaintext_password)

    db.add(new_user)
    db.commit()

    if get_user(email, db):
        return {"Success": True, "message" : "Successfully created account"}
    return {"Success": False, "message" : "Did Not Create Account"}


@app.post("/login")
def login_user(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    """Used to validate user credentials on login"""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")



