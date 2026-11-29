import os
from pathlib import Path
from typing import Annotated, Any

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from psycopg import AsyncConnection
from psycopg.errors import Error as DatabaseError
from redis.exceptions import ConnectionError

from app.core.redis_config import redis_manager
from app.database.connection import database_manager

load_dotenv(Path.cwd().parent / "app" / ".env")

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = str(os.getenv("ALGORITHM"))

oauth2_scheme = OAuth2PasswordBearer("/api/v1/users/login")

revoked_refresh_tokens = set()


async def get_redis():

    if redis_manager.client is None:
        raise ConnectionError

    return redis_manager.client


async def get_db():

    if not database_manager.pool:
        raise DatabaseError

    async with database_manager.pool.connection() as conn:
        yield conn


def get_current_user(token: str = Depends(oauth2_scheme)):

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        if payload["jti"] in revoked_refresh_tokens:
            raise HTTPException(status_code=401, detail="Revoked token")

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="expired token")

    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="invalid token")

    return payload


DbDep = Annotated[AsyncConnection, Depends(get_db)]

currentUserDep = Annotated[dict[str, Any], Depends(get_current_user)]
