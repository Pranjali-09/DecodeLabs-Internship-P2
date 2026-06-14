"""Project 2 — Database Integration (CRUD).

Connects the API to a PostgreSQL database so user records persist. Implements
full Create/Read/Update/Delete with a unique-email constraint enforced at the
database level (duplicate -> HTTP 409 Conflict).
"""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

import models
import schemas
from database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="P2 — Database CRUD", version="1.0.0", lifespan=lifespan)

_DUPLICATE_EMAIL = HTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail="A user with this email already exists.",
)
_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")


@app.post("/users", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(payload: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    user = models.User(**payload.model_dump())
    db.add(user)
    try:
        await db.commit()
        await db.refresh(user)
    except IntegrityError:
        await db.rollback()
        raise _DUPLICATE_EMAIL
    return user


@app.get("/users", response_model=list[schemas.UserResponse])
async def list_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.User))
    return result.scalars().all()


@app.get("/users/{user_id}", response_model=schemas.UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.get(models.User, user_id)
    if user is None:
        raise _NOT_FOUND
    return user


@app.patch("/users/{user_id}", response_model=schemas.UserResponse)
async def update_user(
    user_id: int, payload: schemas.UserUpdate, db: AsyncSession = Depends(get_db)
):
    user = await db.get(models.User, user_id)
    if user is None:
        raise _NOT_FOUND

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(user, field, value)

    try:
        await db.commit()
        await db.refresh(user)
    except IntegrityError:
        await db.rollback()
        raise _DUPLICATE_EMAIL
    return user


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.get(models.User, user_id)
    if user is None:
        raise _NOT_FOUND
    await db.delete(user)
    await db.commit()
