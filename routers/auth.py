from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
import schemas
import models
import auth
from database import get_db

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


# ================================
# REGISTRATION
# ================================

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    ახალი User-ის რეგისტრაცია
    """
    # შემოწმება: username უკვე არსებობს?
    existing_user = db.query(models.User).filter(models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username უკვე დაკავებულია"
        )

    # შემოწმება: email უკვე არსებობს?
    existing_email = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email უკვე დაკავებულია"
        )

    # Password-ის დაჰეშვა
    hashed_password = auth.hash_password(user.password)

    # ახალი User-ის შექმნა
    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# ================================
# LOGIN
# ================================

@router.post("/login", response_model=schemas.Token)
def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
):
    """
    User Login - Token-ის მიღება
    """
    # User-ის პოვნა
    user = db.query(models.User).filter(models.User.username == form_data.username).first()

    # User არ არსებობს?
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="არასწორი username ან password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Password-ის შემოწმება
    if not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="არასწორი username ან password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Token-ის შექმნა
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


# ================================
# CURRENT USER
# ================================

@router.get("/users/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(auth.get_current_active_user)):
    """
    მიმდინარე User-ის ინფორმაცია
    """
    return current_user