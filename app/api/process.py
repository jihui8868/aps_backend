from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.database import get_session
from app.models.process import Process, ProcessStep
from app.schemas.process import ProcessCreate, ProcessListOut, ProcessOut, ProcessUpdate

router = APIRouter(prefix="/processes", tags=["工艺管理"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[ProcessListOut])
async def list_processes(
    search: str | None = None,
    category: str | None = None,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(Process)
    if search:
        q = q.where(or_(Process.code.contains(search), Process.name.contains(search)))
    if category:
        q = q.where(Process.category == category)
    if status:
        q = q.where(Process.status == status)
    q = q.order_by(Process.created_at.desc())
    result = await session.execute(q)
    return result.scalars().all()


@router.get("/{process_id}", response_model=ProcessOut)
async def get_process(process_id: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Process).options(selectinload(Process.steps)).where(Process.id == process_id)
    )
    process = result.scalar_one_or_none()
    if not process:
        raise HTTPException(status_code=404, detail="工艺不存在")
    return process


@router.post("", response_model=ProcessOut)
async def create_process(body: ProcessCreate, session: AsyncSession = Depends(get_session)):
    data = body.model_dump(exclude={"steps"})
    process = Process(**data)
    total = 0
    for s in body.steps:
        step = ProcessStep(**s.model_dump(), process_id="")
        step.process_id = process.id  # will be set by relationship
        total += s.duration
        process.steps.append(step)
    process.total_time = total
    session.add(process)
    await session.commit()
    # reload with steps
    result = await session.execute(
        select(Process).options(selectinload(Process.steps)).where(Process.id == process.id)
    )
    return result.scalar_one()


@router.put("/{process_id}", response_model=ProcessOut)
async def update_process(process_id: str, body: ProcessUpdate, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(Process).options(selectinload(Process.steps)).where(Process.id == process_id)
    )
    process = result.scalar_one_or_none()
    if not process:
        raise HTTPException(status_code=404, detail="工艺不存在")
    data = body.model_dump(exclude={"steps"})
    for k, v in data.items():
        setattr(process, k, v)
    # replace steps
    process.steps.clear()
    total = 0
    for s in body.steps:
        step = ProcessStep(**s.model_dump(), process_id=process_id)
        total += s.duration
        process.steps.append(step)
    process.total_time = total
    await session.commit()
    result = await session.execute(
        select(Process).options(selectinload(Process.steps)).where(Process.id == process_id)
    )
    return result.scalar_one()


@router.delete("/{process_id}")
async def delete_process(process_id: str, session: AsyncSession = Depends(get_session)):
    process = await session.get(Process, process_id)
    if not process:
        raise HTTPException(status_code=404, detail="工艺不存在")
    await session.delete(process)
    await session.commit()
    return {"message": "ok"}
