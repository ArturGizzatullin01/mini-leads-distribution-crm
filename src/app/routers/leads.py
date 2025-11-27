from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories import get_all_leads, get_lead_by_id, get_lead_with_contacts
from app.schemas import LeadResponse
from app.schemas.contact import ContactResponse

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("/", response_model=list[LeadResponse])
async def list_leads(db: AsyncSession = Depends(get_db)):
    """Получить список всех лидов."""
    leads = await get_all_leads(db)
    return [LeadResponse.model_validate(lead) for lead in leads]


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Получить лида по ID."""
    lead = await get_lead_by_id(db, lead_id)

    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    return LeadResponse.model_validate(lead)


@router.get("/{lead_id}/contacts", response_model=list[ContactResponse])
async def get_lead_contacts(
    lead_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Получить все обращения лида."""
    lead = await get_lead_with_contacts(db, lead_id)

    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )

    return [
        ContactResponse(
            id=c.id,
            lead_id=c.lead_id,
            lead_external_id=lead.external_id,
            source_id=c.source_id,
            source_name=c.source.name,
            operator_id=c.operator_id,
            operator_name=c.operator.name if c.operator else None,
            status=c.status,
            message=c.message,
            created_at=c.created_at,
        )
        for c in lead.contacts
    ]
