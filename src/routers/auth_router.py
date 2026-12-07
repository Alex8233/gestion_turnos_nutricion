from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.config.database import get_db

from src.config.dependencies import (
    get_current_user,
    require_admin
)

from src.models.user import User

from src.schemas.user import UserCreate, UserResponse
from src.schemas.auth import LoginRequest, Token

from src.services.user_service import UserService
from src.services.auth_service import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["Autenticacion"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)]
)
def register(
    data: UserCreate,
    db: Session = Depends(get_db)
):

    return UserService(db).create(data)


@router.post(
    "/login",
    response_model=Token
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    return AuthService(db).login(data)


@router.get(
    "/me",
    response_model=UserResponse
)
def me(
    current_user: User = Depends(get_current_user)
):

    return current_user