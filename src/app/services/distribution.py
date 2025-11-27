import random
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Contact, ContactStatus
from app.repositories import (
    create_contact,
    get_assignments_by_source_with_operator,
    get_operator_active_contacts_count,
    get_or_create_lead,
    get_source_by_id,
)
from app.schemas import ContactCreate


@dataclass
class AvailableOperator:

    operator_id: int
    weight: int
    current_load: int
    max_load: int


async def get_available_operators_for_source(
    db: AsyncSession, source_id: int
) -> list[AvailableOperator]:
    assignments = await get_assignments_by_source_with_operator(db, source_id)

    available = []
    for assignment in assignments:
        operator = assignment.operator

        if not operator.is_active:
            continue

        current_load = await get_operator_active_contacts_count(db, operator.id)

        if current_load >= operator.max_load:
            continue

        available.append(
            AvailableOperator(
                operator_id=operator.id,
                weight=assignment.weight,
                current_load=current_load,
                max_load=operator.max_load,
            )
        )

    return available


def select_operator_by_weight(operators: list[AvailableOperator]) -> int | None:
    if not operators:
        return None

    total_weight = sum(op.weight for op in operators)
    random_value = random.uniform(0, total_weight)

    cumulative_weight = 0
    for op in operators:
        cumulative_weight += op.weight
        if random_value <= cumulative_weight:
            return op.operator_id

    return operators[-1].operator_id


async def create_contact_with_distribution(
    db: AsyncSession, contact_data: ContactCreate
) -> Contact:
    source = await get_source_by_id(db, contact_data.source_id)
    if source is None:
        raise ValueError(f"Source with id {contact_data.source_id} not found")

    lead = await get_or_create_lead(
        db, contact_data.lead_external_id, contact_data.lead_name
    )

    available_operators = await get_available_operators_for_source(
        db, contact_data.source_id
    )

    operator_id = select_operator_by_weight(available_operators)

    contact = await create_contact(
        db,
        lead_id=lead.id,
        source_id=contact_data.source_id,
        operator_id=operator_id,
        message=contact_data.message,
        status=ContactStatus.ACTIVE,
    )

    return contact
