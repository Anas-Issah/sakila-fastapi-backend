from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.security import OAuth2PasswordBearer

from app.schemas.films import FilmResponse, TitleSearch
from app.services import film_services
from app.services.user_services import user_rate_limit

from ..dependencies import DbDep, currentUserDep

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/users/login")

router = APIRouter(prefix="/films", tags=["Films"])


@router.get(
    "/{film_id}",
    response_model=FilmResponse,
    dependencies=[Depends(user_rate_limit(10, 60000))],
)
async def get_film(film_id: int, conn: DbDep, current_user: currentUserDep):

    return await film_services.get_film(film_id, conn)


@router.get(
    "",
    response_model=list[FilmResponse],
    dependencies=[Depends(user_rate_limit(10, 60000))],
)
async def get_films(
    conn: DbDep,
    current_user: currentUserDep,
    page: int | None = None,
    limit: int | None = None,
):

    return await film_services.get_films(page, limit, conn)


@router.get(
    "/search/",
    response_model=FilmResponse,
    dependencies=[Depends(user_rate_limit(10, 60000))],
)
async def search_by_title(
    current_user: currentUserDep,
    conn: DbDep,
    film_title: Annotated[TitleSearch, Query()],
):

    return await film_services.search_by_title(film_title.title, conn)
