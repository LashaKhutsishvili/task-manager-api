from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import schemas
import models
from database import get_db


# Password Hashing Configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT Configuration
SECRET_KEY = "your-secret-key-keep-it-secret-and-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# OAuth2 Configuration
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


# ================================
# PASSWORD FUNCTIONS
# ================================


def hash_password(password: str) -> str:
    """Password-ის დაჰეშვა"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Password-ის შემოწმება"""
    return pwd_context.verify(plain_password, hashed_password)


# ================================
# JWT TOKEN FUNCTIONS
# ================================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """JWT Access Token-ის შექმნა"""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def verify_token(token: str, credentials_exception) -> schemas.TokenData:
    """JWT Token-ის შემოწმება და დეკოდირება"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")

        if username is None:
            raise credentials_exception

        token_data = schemas.TokenData(username=username)
        return token_data

    except JWTError:
        raise credentials_exception


# ================================
# DEPENDENCY - Current User
# ================================

def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
) -> models.User:
    """
    Token-დან მიმდინარე User-ის მიღება

    ეს არის Dependency რომელსაც Protected Endpoints-ები გამოიყენებენ
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Token-ის შემოწმება
    token_data = verify_token(token, credentials_exception)

    # User-ის პოვნა Database-ში
    user = db.query(models.User).filter(models.User.username == token_data.username).first()

    if user is None:
        raise credentials_exception

    return user


def get_current_active_user(current_user: models.User = Depends(get_current_user)) -> models.User:
    """
    მხოლოდ აქტიური User-ების დაშვება
    """
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    return current_user