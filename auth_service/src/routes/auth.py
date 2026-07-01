from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from auth_service.src.database import get_session
from auth_service.src.schemas.auth import UserCreate, UserResponse, TokenResponse
from auth_service.src.services.auth import AuthService

router = APIRouter(tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_session)):
    auth_service = AuthService(db)
    try:
        user = await auth_service.register_user(payload.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return user


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserCreate, db: AsyncSession = Depends(get_session)):
    auth_service = AuthService(db)
    try:
        token = await auth_service.authenticate_user(payload.email, payload.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"access_token": token, "token_type": "bearer"}
