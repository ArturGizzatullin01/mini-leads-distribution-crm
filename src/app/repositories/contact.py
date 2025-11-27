from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Contact, ContactStatus

from .base import create, delete, get_by_id, update


async def get_contact_by_id(db: AsyncSession, contact_id: int) -> Contact | None:
    return await get_by_id(db, Contact, contact_id)


async def get_contact_with_relations(
    db: AsyncSession, contact_id: int
) -> Contact | None:
    result = await db.execute(
        select(Contact)
        .options(
            selectinload(Contact.lead),
            selectinload(Contact.source),
            selectinload(Contact.operator),
        )
        .where(Contact.id == contact_id)
    )
    return result.scalar_one_or_none()


async def get_contacts_filtered(
    db: AsyncSession,
    *,
    lead_external_id: str | None = None,
    source_id: int | None = None,
    operator_id: int | None = None,
) -> Sequence[Contact]:
    query = select(Contact).options(
        selectinload(Contact.lead),
        selectinload(Contact.source),
        selectinload(Contact.operator),
    )

    if lead_external_id:
        query = query.join(Contact.lead).where(
            Contact.lead.has(external_id=lead_external_id)
        )

    if source_id:
        query = query.where(Contact.source_id == source_id)

    if operator_id:
        query = query.where(Contact.operator_id == operator_id)

    query = query.order_by(Contact.created_at.desc())

    result = await db.execute(query)
    return result.scalars().all()


async def get_operator_active_contacts_count(
    db: AsyncSession, operator_id: int
) -> int:
    result = await db.execute(
        select(func.count(Contact.id))
        .where(Contact.operator_id == operator_id)
        .where(Contact.status == ContactStatus.ACTIVE)
    )
    return result.scalar() or 0


async def create_contact(
    db: AsyncSession,
    lead_id: int,
    source_id: int,
    *,
    operator_id: int | None = None,
    message: str | None = None,
    status: ContactStatus = ContactStatus.ACTIVE,
    flush: bool = True,
) -> Contact:
    return await create(
        db,
        Contact,
        {
            "lead_id": lead_id,
            "source_id": source_id,
            "operator_id": operator_id,
            "message": message,
            "status": status,
        },
        flush=flush,
    )


async def update_contact(
    db: AsyncSession,
    contact: Contact,
    data: dict,
) -> Contact:
    return await update(db, contact, data)


async def update_contact_status(
    db: AsyncSession,
    contact: Contact,
    status: ContactStatus,
) -> Contact:
    return await update(db, contact, {"status": status})


async def delete_contact(db: AsyncSession, contact: Contact) -> None:
    await delete(db, contact)
