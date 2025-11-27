from datetime import datetime

from pydantic import BaseModel, Field

from app.models.contact import ContactStatus


class ContactCreate(BaseModel):
    lead_external_id: str = Field(..., min_length=1, max_length=255)
    lead_name: str | None = None
    source_id: int
    message: str | None = None


class ContactResponse(BaseModel):
    id: int
    lead_id: int
    lead_external_id: str
    source_id: int
    source_name: str
    operator_id: int | None
    operator_name: str | None
    status: ContactStatus
    message: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ContactStatusUpdate(BaseModel):
    status: ContactStatus

