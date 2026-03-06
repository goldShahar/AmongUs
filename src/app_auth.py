from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi import Depends, HTTPException, status
from typing import Annotated

import src.config as config


security = HTTPBasic()


def get_current_username(credentials: Annotated[HTTPBasicCredentials, Depends(security)]):
    current_password_bytes = credentials.password.encode("utf8")
    correct_password_bytes = get_password(credentials.username).encode("utf8")

    if (correct_password_bytes is None or
        correct_password_bytes != current_password_bytes):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )

    return credentials.username


def get_password(username: str) -> str | None:
    user = config.mongo_client["admin-user-pass"]["admin-user-pass"].find_one({"username": username}, { "_id": 0 })
    if user:
        return user["password"]
    else:
        return None