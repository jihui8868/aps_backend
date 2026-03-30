from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_session
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceOut, DeviceUpdate

router = APIRouter(prefix="/devices", tags=["设备管理"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[DeviceOut])
async def list_devices(
    search: str | None = None,
    type: str | None = None,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(Device)
    if search:
        q = q.where(or_(Device.code.contains(search), Device.name.contains(search)))
    if type:
        q = q.where(Device.type == type)
    if status:
        q = q.where(Device.status == status)
    q = q.order_by(Device.created_at.desc())
    result = await session.execute(q)
    return result.scalars().all()


@router.post("", response_model=DeviceOut)
async def create_device(body: DeviceCreate, session: AsyncSession = Depends(get_session)):
    device = Device(**body.model_dump())
    session.add(device)
    await session.commit()
    await session.refresh(device)
    return device


@router.put("/{device_id}", response_model=DeviceOut)
async def update_device(device_id: str, body: DeviceUpdate, session: AsyncSession = Depends(get_session)):
    device = await session.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    for k, v in body.model_dump().items():
        setattr(device, k, v)
    await session.commit()
    await session.refresh(device)
    return device


@router.delete("/{device_id}")
async def delete_device(device_id: str, session: AsyncSession = Depends(get_session)):
    device = await session.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    await session.delete(device)
    await session.commit()
    return {"message": "ok"}
