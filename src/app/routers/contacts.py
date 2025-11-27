from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Contact
from app.repositories import (
    get_contact_with_relations,
    get_contacts_filtered,
    update_contact_status,
)
from app.schemas import ContactCreate, ContactResponse, ContactStatusUpdate
from app.services.distribution import create_contact_with_distribution

router = APIRouter(prefix="/contacts", tags=["contacts"])


def build_contact_response(contact: Contact) -> ContactResponse:
    """Построить ответ с данными обращения."""
    return ContactResponse(
        id=contact.id,
        lead_id=contact.lead_id,
        lead_external_id=contact.lead.external_id,
        source_id=contact.source_id,
        source_name=contact.source.name,
        operator_id=contact.operator_id,
        operator_name=contact.operator.name if contact.operator else None,
        status=contact.status,
        message=contact.message,
        created_at=contact.created_at,
    )


@router.post("/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(
    contact_data: ContactCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Зарегистрировать новое обращение.

    Автоматически:
    - Находит или создаёт лида по external_id
    - Выбирает оператора по весам с учётом лимитов
    - Создаёт обращение
    """
    try:
        contact = await create_contact_with_distribution(db, contact_data)
        await db.commit()

        contact = await get_contact_with_relations(db, contact.id)

        return build_contact_response(contact)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/", response_model=list[ContactResponse])
async def list_contacts(
    lead_external_id: str | None = None,
    source_id: int | None = None,
    operator_id: int | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Получить список обращений с опциональной фильтрацией."""
    contacts = await get_contacts_filtered(
        db,
        lead_external_id=lead_external_id,
        source_id=source_id,
        operator_id=operator_id,
    )

    return [build_contact_response(c) for c in contacts]


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(
    contact_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Получить обращение по ID."""
    contact = await get_contact_with_relations(db, contact_id)

    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found",
        )

    return build_contact_response(contact)


@router.patch("/{contact_id}/status", response_model=ContactResponse)
async def update_status(
    contact_id: int,
    status_data: ContactStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Обновить статус обращения (active/closed)."""
    contact = await get_contact_with_relations(db, contact_id)

    if contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found",
        )

    await update_contact_status(db, contact, status_data.status)
    await db.commit()

    contact = await get_contact_with_relations(db, contact_id)

    return build_contact_response(contact)
