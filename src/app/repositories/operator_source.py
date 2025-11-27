from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import OperatorSource

from .base import create, delete


async def get_assignments_by_source(
    db: AsyncSession, source_id: int
) -> Sequence[OperatorSource]:
    result = await db.execute(
        select(OperatorSource).where(OperatorSource.source_id == source_id)
    )
    return result.scalars().all()


async def get_assignments_by_source_with_operator(
    db: AsyncSession, source_id: int
) -> Sequence[OperatorSource]:
    result = await db.execute(
        select(OperatorSource)
        .options(selectinload(OperatorSource.operator))
        .where(OperatorSource.source_id == source_id)
    )
    return result.scalars().all()


async def get_assignments_by_operator(
    db: AsyncSession, operator_id: int
) -> Sequence[OperatorSource]:
    result = await db.execute(
        select(OperatorSource).where(OperatorSource.operator_id == operator_id)
    )
    return result.scalars().all()


async def create_assignment(
    db: AsyncSession,
    operator_id: int,
    source_id: int,
    *,
    weight: int = 1,
    flush: bool = True,
) -> OperatorSource:
    return await create(
        db,
        OperatorSource,
        {"operator_id": operator_id, "source_id": source_id, "weight": weight},
        flush=flush,
    )


async def delete_assignment(
    db: AsyncSession, assignment: OperatorSource
) -> None:
    await delete(db, assignment)


async def delete_assignments_by_source(
    db: AsyncSession, source_id: int
) -> None:
    assignments = await get_assignments_by_source(db, source_id)
    for assignment in assignments:
        await db.delete(assignment)


async def replace_source_assignments(
    db: AsyncSession,
    source_id: int,
    new_assignments: list[dict],
) -> Sequence[OperatorSource]:
    await delete_assignments_by_source(db, source_id)
    
    created = []
    for data in new_assignments:
        assignment = await create_assignment(
            db,
            operator_id=data["operator_id"],
            source_id=source_id,
            weight=data.get("weight", 1),
        )
        created.append(assignment)
    
    return created
