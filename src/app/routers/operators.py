from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories import (
    create_operator,
    delete_operator,
    get_all_operators,
    get_operator_active_contacts_count,
    get_operator_by_id,
    update_operator,
)
from app.schemas import OperatorCreate, OperatorResponse, OperatorUpdate

router = APIRouter(prefix="/operators", tags=["operators"])


@router.post("/", response_model=OperatorResponse, status_code=status.HTTP_201_CREATED)
async def create_new_operator(
    operator_data: OperatorCreate,
    db: AsyncSession = Depends(get_db),
):
    """Создать нового оператора."""
    operator = await create_operator(
        db,
        name=operator_data.name,
        is_active=operator_data.is_active,
        max_load=operator_data.max_load,
    )
    await db.commit()

    return OperatorResponse(
        id=operator.id,
        name=operator.name,
        is_active=operator.is_active,
        max_load=operator.max_load,
        current_load=0,
    )


@router.get("/", response_model=list[OperatorResponse])
async def list_operators(db: AsyncSession = Depends(get_db)):
    """Получить список всех операторов."""
    operators = await get_all_operators(db)

    response = []
    for op in operators:
        current_load = await get_operator_active_contacts_count(db, op.id)
        response.append(
            OperatorResponse(
                id=op.id,
                name=op.name,
                is_active=op.is_active,
                max_load=op.max_load,
                current_load=current_load,
            )
        )

    return response


@router.get("/{operator_id}", response_model=OperatorResponse)
async def get_operator(
    operator_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Получить оператора по ID."""
    operator = await get_operator_by_id(db, operator_id)

    if operator is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operator not found",
        )

    current_load = await get_operator_active_contacts_count(db, operator.id)
    return OperatorResponse(
        id=operator.id,
        name=operator.name,
        is_active=operator.is_active,
        max_load=operator.max_load,
        current_load=current_load,
    )


@router.patch("/{operator_id}", response_model=OperatorResponse)
async def update_existing_operator(
    operator_id: int,
    operator_data: OperatorUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Обновить оператора (активность, лимит нагрузки)."""
    operator = await get_operator_by_id(db, operator_id)

    if operator is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operator not found",
        )

    update_data = operator_data.model_dump(exclude_unset=True)
    await update_operator(db, operator, update_data)
    await db.commit()

    current_load = await get_operator_active_contacts_count(db, operator.id)
    return OperatorResponse(
        id=operator.id,
        name=operator.name,
        is_active=operator.is_active,
        max_load=operator.max_load,
        current_load=current_load,
    )


@router.delete("/{operator_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_existing_operator(
    operator_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Удалить оператора."""
    operator = await get_operator_by_id(db, operator_id)

    if operator is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Operator not found",
        )

    await delete_operator(db, operator)
    await db.commit()
