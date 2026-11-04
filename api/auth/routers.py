from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, or_
from starlette import status

from api.auth.models import UserSchema
from api.db import SessionDep
from api.db.models import User, UserRole
from api.utils.hashed_password import hash_password, verify_password
from api.utils.jwt_token import create_access_token
from api.dependecies.current_user import current_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# Ручка регистрации
@router.post("/registration", status_code=status.HTTP_201_CREATED)
async def registration(user: UserSchema, session: SessionDep):
    user_db = await session.execute(
        select(User).where(or_(User.email == user.email, User.phone_number == user.phone_number))
    )
    if user_db.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким email или телефоном уже существует"
        )

    new_user = User(
        last_name=user.last_name,
        first_name=user.first_name,
        middle_name=user.middle_name,
        email=user.email,
        password=hash_password(user.password),
        phone_number=user.phone_number,
        role=UserRole.USER
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)

    return {
        "status": "success",
        "message": "Пользователь успешно создан",
        "user": {
            "id": new_user.id,
            "login": new_user.email,
            "role": new_user.role,
        },
        "access_token": create_access_token(new_user.id),
        "token_type": "bearer"
    }

# Ручка авторизации
@router.post("/login", status_code=status.HTTP_200_OK)
async def login(
    session: SessionDep,
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    # ИСПРАВЛЕНО: OAuth2PasswordRequestForm не имеет поля email, используем username
    user_db = await session.execute(select(User).where(User.email == form_data.username))
    user = user_db.scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }


# Ручка получения сведений о пользователе
@router.get("/me", status_code=status.HTTP_200_OK)
async def get_me(current_user: User = Depends(current_user)):
    return {
        "id": current_user.id,
        "last_name": current_user.last_name,
        "first_name": current_user.first_name,
        "middle_name": current_user.middle_name,
        "email": current_user.email,
        "phone_number": current_user.phone_number,
        "role": current_user.role
    }