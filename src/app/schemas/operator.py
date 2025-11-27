from pydantic import BaseModel, Field


class OperatorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    is_active: bool = True
    max_load: int = Field(default=10, ge=1)


class OperatorCreate(OperatorBase):
    pass


class OperatorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    is_active: bool | None = None
    max_load: int | None = Field(default=None, ge=1)


class OperatorResponse(OperatorBase):
    id: int
    current_load: int = 0

    model_config = {"from_attributes": True}


class OperatorSourceAssignment(BaseModel):
    operator_id: int
    weight: int = Field(default=1, ge=1)

