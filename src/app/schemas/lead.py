from pydantic import BaseModel, Field


class LeadBase(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=255)
    name: str | None = None


class LeadCreate(LeadBase):
    pass


class LeadResponse(LeadBase):
    id: int

    model_config = {"from_attributes": True}

