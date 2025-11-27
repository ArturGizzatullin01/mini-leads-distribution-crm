from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Source
from app.repositories import (
    create_assignment,
    create_source,
    delete_source,
    get_all_sources,
    get_assignments_by_source_with_operator,
    get_source_by_id,
    get_source_by_name,
    operator_exists,
    replace_source_assignments,
    update_source,
)
from app.schemas import (
    OperatorWeight,
    SourceCreate,
    SourceOperatorsUpdate,
    SourceResponse,
    SourceUpdate,
)

router = APIRouter(prefix="/sources", tags=["sources"])


async def build_source_response(db: AsyncSession, source: Source) -> SourceResponse:
    """Построить ответ с данными источника и его операторами."""
    assignments = await get_assignments_by_source_with_operator(db, source.id)

    operators = [
        OperatorWeight(
            operator_id=a.operator.id,
            operator_name=a.operator.name,
            weight=a.weight,
        )
        for a in assignments
    ]

    return SourceResponse(
        id=source.id,
        name=source.name,
        description=source.description,
        operators=operators,
    )


@router.post("/", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_new_source(
    source_data: SourceCreate,
    db: AsyncSession = Depends(get_db),
):
    """Создать новый источник (бот) с опциональной настройкой операторов."""
    existing = await get_source_by_name(db, source_data.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source with this name already exists",
        )

    source = await create_source(
        db, name=source_data.name, description=source_data.description
    )

    for op_assignment in source_data.operators:
        if not await operator_exists(db, op_assignment.operator_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Operator with id {op_assignment.operator_id} not found",
            )

        await create_assignment(
            db,
            operator_id=op_assignment.operator_id,
            source_id=source.id,
            weight=op_assignment.weight,
        )

    await db.commit()

    return await build_source_response(db, source)


@router.get("/", response_model=list[SourceResponse])
async def list_sources(db: AsyncSession = Depends(get_db)):
    """Получить список всех источников."""
    sources = await get_all_sources(db)
    return [await build_source_response(db, s) for s in sources]


@router.get("/{source_id}", response_model=SourceResponse)
async def get_source(
    source_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Получить источник по ID."""
    source = await get_source_by_id(db, source_id)

    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )

    return await build_source_response(db, source)


@router.patch("/{source_id}", response_model=SourceResponse)
async def update_existing_source(
    source_id: int,
    source_data: SourceUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Обновить источник."""
    source = await get_source_by_id(db, source_id)

    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )

    update_data = source_data.model_dump(exclude_unset=True)
    await update_source(db, source, update_data)
    await db.commit()

    return await build_source_response(db, source)


@router.put("/{source_id}/operators", response_model=SourceResponse)
async def update_source_operators(
    source_id: int,
    operators_data: SourceOperatorsUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Обновить список операторов источника и их веса."""
    source = await get_source_by_id(db, source_id)

    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )

    for op_assignment in operators_data.operators:
        if not await operator_exists(db, op_assignment.operator_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Operator with id {op_assignment.operator_id} not found",
            )

    new_assignments = [
        {"operator_id": op.operator_id, "weight": op.weight}
        for op in operators_data.operators
    ]
    await replace_source_assignments(db, source_id, new_assignments)
    await db.commit()

    return await build_source_response(db, source)


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_existing_source(
    source_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Удалить источник."""
    source = await get_source_by_id(db, source_id)

    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source not found",
        )

    await delete_source(db, source)
    await db.commit()
