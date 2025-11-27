from pydantic import BaseModel, Field

from app.schemas.operator import OperatorSourceAssignment


class SourceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None


class SourceCreate(SourceBase):
    operators: list[OperatorSourceAssignment] = []


class SourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None


class OperatorWeight(BaseModel):
    operator_id: int
    operator_name: str
    weight: int

    model_config = {"from_attributes": True}


class SourceResponse(SourceBase):
    id: int
    operators: list[OperatorWeight] = []

    model_config = {"from_attributes": True}


class SourceOperatorsUpdate(BaseModel):
    """Обновление списка операторов источника с их весами."""
    operators: list[OperatorSourceAssignment]

