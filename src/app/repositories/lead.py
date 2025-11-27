from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Contact, Lead

from .base import create, delete, get_all, get_by_id, update


async def get_lead_by_id(db: AsyncSession, lead_id: int) -> Lead | None:
    return await get_by_id(db, Lead, lead_id)


async def get_lead_by_external_id(db: AsyncSession, external_id: str) -> Lead | None:
    result = await db.execute(
        select(Lead).where(Lead.external_id == external_id)
    )
    return result.scalar_one_or_none()


async def get_all_leads(db: AsyncSession) -> Sequence[Lead]:
    return await get_all(db, Lead)


async def get_lead_with_contacts(
    db: AsyncSession, lead_id: int
) -> Lead | None:
    result = await db.execute(
        select(Lead)
        .options(
            selectinload(Lead.contacts).selectinload(Contact.source),
            selectinload(Lead.contacts).selectinload(Contact.operator),
        )
        .where(Lead.id == lead_id)
    )
    return result.scalar_one_or_none()


async def create_lead(
    db: AsyncSession,
    external_id: str,
    name: str | None = None,
    *,
    flush: bool = True,
) -> Lead:
    return await create(
        db, Lead, {"external_id": external_id, "name": name}, flush=flush
    )


async def get_or_create_lead(
    db: AsyncSession,
    external_id: str,
    name: str | None = None,
) -> Lead:
    lead = await get_lead_by_external_id(db, external_id)
    if lead is None:
        lead = await create_lead(db, external_id, name)
    return lead


async def update_lead(
    db: AsyncSession,
    lead: Lead,
    data: dict,
) -> Lead:
    return await update(db, lead, data)


async def delete_lead(db: AsyncSession, lead: Lead) -> None:
    await delete(db, lead)

