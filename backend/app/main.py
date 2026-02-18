from fastapi import FastAPI, Depends, HTTPException, status, Form, Response, Cookie
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Used for token access
from datetime import datetime, timedelta, timezone
import jwt
from jwt import PyJWTError
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError

# Password Hashing / Security
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash

from typing import Annotated
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID, uuid4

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
    id: UUID | None = None


# OAUTH2 Password
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Password hash init
password_hash = PasswordHash.recommended()

def hash_password(plaintext_password: str):
    """Hashes a plaintext password to be stored in the Users DB"""
    return password_hash.hash(plaintext_password)

def verify_password(plaintext_password: str, hashed_password: str):
    """Verifies that a plaintext_password and hashed_password values match"""
    return password_hash.verify(plaintext_password, hashed_password)

def get_user( db: Session, id: UUID = None, email: str = None):
    """Pulls user from AWS DB and returns that user"""
    if id:
        stmt = select(User).where(User.id == id)    # runs query to search AWS DB on token data
    elif email:
        stmt = select(User).where(User.email == email)    # runs query to search AWS DB on token data

    user = db.execute(stmt).scalar_one_or_none()

    return user

# DEBUG
def get_all_users(db: Session):
    """DEBUG returns all user emails in Database"""
    stmt = select(User.email)
    return db.execute(stmt).scalars()

def authenticate_user(email: str, plaintext_password: str, db: Session):
    """Used to authenticate users for login, and registration checks"""
    user = get_user(email=email, db=db)
    if not user or not verify_password(plaintext_password, user._password_hash):
        raise HTTPException(status_code=401, detail="Incorrect Username or Password")
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """Create a short lived access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    """Creates a long lived refresh token"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=14)
    to_encode.update({"exp" : expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db)):
    """Check if user token is valid"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id = payload.get("sub")
        if id is None:
            raise credentials_exception
        id = UUID(id)
    except (PyJWTError, ValueError):
        raise credentials_exception
        
    user = get_user(id=id, db=db)
    if not user:
        raise credentials_exception
    return user

    
@app.post("/register")
async def register_user(
    email: str = Form(...),  
    plaintext_password: str = Form(...), 
    username: str | None = Form(...),
    db: Session = Depends(get_db)
    ):
    """Registers a new user with a unique email, adding it to db and printing Sucess and message about success"""
    user = get_user(email=email, db=db)
    if user:
        return {"Success" : False, "message": f'Account Already Registered at {email}'}
    
    new_user = User()
    new_user.email = email
    new_user.username = username
    new_user._password_hash = hash_password(plaintext_password)     # hashes password and stores the hashed password into db

    db.add(new_user)
    db.commit()

    # DEBUG used to return if user was created successfully
    if get_user(email=email, db=db):
        return {"Success": True, "message" : "Successfully created account"}
    return {"Success": False, "message" : "Did Not Create Account"}


@app.post("/login", response_model=Token)
async def login_user(response: Response, form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    """Used to validate user credentials on login"""
    user = authenticate_user(email=form_data.username, plaintext_password=form_data.password, db=db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id), "type" : "access"}, expires_delta=access_token_expires
    )

    refresh_token = create_refresh_token(
        data={"sub": str(user.id), "type" : "refresh"}
    )
    
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite='strict',
        max_age= 60 * 60 * 24 * 14
    )

    return Token(access_token=access_token, token_type="bearer")

@app.post("/auth/refresh")
def refresh_access_token(refresh_token: str = Cookie(None)):

    token_exception = HTTPException(
        status_code=401, 
        detail="Invalid Refresh Token"
    )

    if not refresh_token:
        raise token_exception
    
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])

        if payload.get("type") != "refresh":
            raise token_exception
        
        user_id = payload.get("sub")

    except InvalidTokenError:
        raise token_exception
    
    except ExpiredSignatureError:
        raise token_exception

    new_access_token = create_access_token(
        data={"sub" : user_id},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    ) 

    return Token(new_access_token, "access")

@app.get("/protected")
def protected(current_user = Depends(get_current_user)):
    return {"user" : current_user}