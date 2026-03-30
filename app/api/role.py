from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_session
from app.models.role import Role
from app.schemas.role import RoleCreate, RoleOut, RoleUpdate

router = APIRouter(prefix="/roles", tags=["角色管理"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[RoleOut])
async def list_roles(
    search: str | None = None,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(Role)
    if search:
        q = q.where(or_(Role.code.contains(search), Role.name.contains(search)))
    if status:
        q = q.where(Role.status == status)
    q = q.order_by(Role.created_at.desc())
    result = await session.execute(q)
    return result.scalars().all()


@router.post("", response_model=RoleOut)
async def create_role(body: RoleCreate, session: AsyncSession = Depends(get_session)):
    role = Role(**body.model_dump())
    session.add(role)
    await session.commit()
    await session.refresh(role)
    return role


@router.put("/{role_id}", response_model=RoleOut)
async def update_role(role_id: str, body: RoleUpdate, session: AsyncSession = Depends(get_session)):
    role = await session.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    for k, v in body.model_dump().items():
        setattr(role, k, v)
    await session.commit()
    await session.refresh(role)
    return role


@router.delete("/{role_id}")
async def delete_role(role_id: str, session: AsyncSession = Depends(get_session)):
    role = await session.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    await session.delete(role)
    await session.commit()
    return {"message": "ok"}
