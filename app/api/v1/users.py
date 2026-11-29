from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.schemas.user import NewUser
from app.services import user_services

from ..dependencies import DbDep

router = APIRouter(prefix="/users", tags=["User"])

oauth2_scheme = OAuth2PasswordBearer("/api/v1/users/login")


@router.post("/create")
async def create_user(
    new_user: NewUser,
    conn: DbDep,
):

    return user_services.create_user(new_user.username, new_user.password, conn)


@router.post("/login")
async def login(
    conn: DbDep,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
):

    return await user_services.login(form.username, form.password, conn)


@router.post("/refresh")
async def refreh_token(token: str = Depends(oauth2_scheme)):

    return user_services.refresh_token(token)
