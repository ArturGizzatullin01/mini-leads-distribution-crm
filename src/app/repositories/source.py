from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Source

from .base import create, delete, get_all, get_by_id, update


async def get_source_by_id(db: AsyncSession, source_id: int) -> Source | None:
    return await get_by_id(db, Source, source_id)


async def get_source_by_name(db: AsyncSession, name: str) -> Source | None:
    result = await db.execute(
        select(Source).where(Source.name == name)
    )
    return result.scalar_one_or_none()


async def get_all_sources(db: AsyncSession) -> Sequence[Source]:
    return await get_all(db, Source)


async def create_source(
    db: AsyncSession,
    name: str,
    *,
    description: str | None = None,
    flush: bool = True,
) -> Source:
    return await create(
        db, Source, {"name": name, "description": description}, flush=flush
    )


async def update_source(
    db: AsyncSession,
    source: Source,
    data: dict,
) -> Source:
    return await update(db, source, data)


async def delete_source(db: AsyncSession, source: Source) -> None:
    await delete(db, source)


async def source_exists(db: AsyncSession, source_id: int) -> bool:
    result = await db.execute(
        select(Source.id).where(Source.id == source_id)
    )
    return result.scalar_one_or_none() is not None


async def source_name_exists(db: AsyncSession, name: str) -> bool:
    result = await db.execute(
        select(Source.id).where(Source.name == name)
    )
    return result.scalar_one_or_none() is not None
