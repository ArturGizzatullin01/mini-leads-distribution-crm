from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Operator

from .base import create, delete, get_all, get_by_id, update


async def get_operator_by_id(db: AsyncSession, operator_id: int) -> Operator | None:
    return await get_by_id(db, Operator, operator_id)


async def get_all_operators(db: AsyncSession) -> Sequence[Operator]:
    return await get_all(db, Operator)


async def get_active_operators(db: AsyncSession) -> Sequence[Operator]:
    result = await db.execute(
        select(Operator).where(Operator.is_active == True)  # noqa: E712
    )
    return result.scalars().all()


async def create_operator(
    db: AsyncSession,
    name: str,
    *,
    is_active: bool = True,
    max_load: int = 10,
    flush: bool = True,
) -> Operator:
    return await create(
        db,
        Operator,
        {"name": name, "is_active": is_active, "max_load": max_load},
        flush=flush,
    )


async def update_operator(
    db: AsyncSession,
    operator: Operator,
    data: dict,
) -> Operator:
    return await update(db, operator, data)


async def delete_operator(db: AsyncSession, operator: Operator) -> None:
    await delete(db, operator)


async def operator_exists(db: AsyncSession, operator_id: int) -> bool:
    result = await db.execute(
        select(Operator.id).where(Operator.id == operator_id)
    )
    return result.scalar_one_or_none() is not None
