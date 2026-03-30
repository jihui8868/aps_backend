from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_session
from app.models.schedule import ScheduleHistory
from app.schemas.schedule import ScheduleCreate, ScheduleOut

router = APIRouter(prefix="/schedules", tags=["排程历史"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[ScheduleOut])
async def list_schedules(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(ScheduleHistory).order_by(ScheduleHistory.id.desc()))
    return result.scalars().all()


@router.post("", response_model=ScheduleOut)
async def create_schedule(body: ScheduleCreate, session: AsyncSession = Depends(get_session)):
    record = ScheduleHistory(**body.model_dump())
    session.add(record)
    await session.commit()
    await session.refresh(record)
    return record


@router.delete("/clear")
async def clear_schedules(session: AsyncSession = Depends(get_session)):
    await session.execute(delete(ScheduleHistory))
    await session.commit()
    return {"message": "ok"}


@router.delete("/{schedule_id}")
async def delete_schedule(schedule_id: int, session: AsyncSession = Depends(get_session)):
    record = await session.get(ScheduleHistory, schedule_id)
    if record:
        await session.delete(record)
        await session.commit()
    return {"message": "ok"}
