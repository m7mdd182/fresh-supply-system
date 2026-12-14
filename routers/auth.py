from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.user_schema import UserCreate, UserLogin
from services.auth_service import AuthService

router = APIRouter()


@router.post("/register")
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    return AuthService.register_user(db, user_data)


@router.post("/login")
def login_user(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    return AuthService.login_user(db, login_data)