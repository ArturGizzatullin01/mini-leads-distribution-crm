from typing import Any, Sequence, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from app.database import Base

ModelType = TypeVar("ModelType", bound=Base)


async def get_by_id(
    db: AsyncSession,
    model: type[ModelType],
    entity_id: int,
) -> ModelType | None:
    result = await db.execute(select(model).where(model.id == entity_id))
    return result.scalar_one_or_none()


async def get_all(
    db: AsyncSession,
    model: type[ModelType],
) -> Sequence[ModelType]:
    result = await db.execute(select(model))
    return result.scalars().all()


async def create(
    db: AsyncSession,
    model: type[ModelType],
    data: dict[str, Any],
    *,
    flush: bool = True,
) -> ModelType:
    entity = model(**data)
    db.add(entity)
    if flush:
        await db.flush()
        await db.refresh(entity)
    return entity


async def update(
    db: AsyncSession,
    entity: ModelType,
    data: dict[str, Any],
) -> ModelType:
    for field, value in data.items():
        setattr(entity, field, value)
    await db.flush()
    await db.refresh(entity)
    return entity


async def delete(
    db: AsyncSession,
    entity: ModelType,
) -> None:
    await db.delete(entity)


async def exists(
    db: AsyncSession,
    model: type[ModelType],
    entity_id: int,
) -> bool:
    result = await db.execute(select(model.id).where(model.id == entity_id))
    return result.scalar_one_or_none() is not None


async def execute_query(
    db: AsyncSession,
    query: Select,
) -> Sequence[Any]:
    result = await db.execute(query)
    return result.scalars().all()
