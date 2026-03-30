from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.security import hash_password
from app.database import get_session
from app.models.user import User
from app.schemas.user import StatusUpdate, UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["用户管理"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[UserOut])
async def list_users(
    search: str | None = None,
    role: str | None = None,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(User)
    if search:
        q = q.where(or_(User.username.contains(search), User.real_name.contains(search)))
    if role:
        q = q.where(User.role == role)
    if status:
        q = q.where(User.status == status)
    q = q.order_by(User.created_at.desc())
    result = await session.execute(q)
    return result.scalars().all()


@router.post("", response_model=UserOut)
async def create_user(body: UserCreate, session: AsyncSession = Depends(get_session)):
    user = User(
        username=body.username,
        password_hash=hash_password(body.password),
        real_name=body.real_name,
        role=body.role,
        department=body.department,
        phone=body.phone,
        email=body.email,
        status=body.status,
        remark=body.remark,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


@router.put("/{user_id}", response_model=UserOut)
async def update_user(user_id: str, body: UserUpdate, session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    for k, v in body.model_dump().items():
        setattr(user, k, v)
    await session.commit()
    await session.refresh(user)
    return user


@router.delete("/{user_id}")
async def delete_user(user_id: str, session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    await session.delete(user)
    await session.commit()
    return {"message": "ok"}


@router.put("/{user_id}/status", response_model=UserOut)
async def update_user_status(user_id: str, body: StatusUpdate, session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.status = body.status
    await session.commit()
    await session.refresh(user)
    return user


@router.put("/{user_id}/reset-password", response_model=UserOut)
async def reset_password(user_id: str, session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.password_hash = hash_password("123456")
    await session.commit()
    await session.refresh(user)
    return user
