from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_session
from app.models.dict_item import DictItem
from app.schemas.dict_item import CategoryOut, DictItemCreate, DictItemOut, DictItemUpdate, StatusUpdate

router = APIRouter(prefix="/dicts", tags=["数据字典"], dependencies=[Depends(get_current_user)])


@router.get("/categories", response_model=list[CategoryOut])
async def list_categories(
    search: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(DictItem.category, func.count(DictItem.id).label("count")).group_by(DictItem.category)
    if search:
        q = q.where(DictItem.category.contains(search))
    result = await session.execute(q)
    return [CategoryOut(category=row[0], count=row[1]) for row in result.all()]


@router.get("/items", response_model=list[DictItemOut])
async def list_items(
    category: str | None = None,
    search: str | None = None,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(DictItem)
    if category:
        q = q.where(DictItem.category == category)
    if search:
        q = q.where(or_(DictItem.key.contains(search), DictItem.name.contains(search)))
    if status:
        q = q.where(DictItem.status == status)
    q = q.order_by(DictItem.category, DictItem.sort)
    result = await session.execute(q)
    return result.scalars().all()


@router.post("/items", response_model=DictItemOut)
async def create_item(body: DictItemCreate, session: AsyncSession = Depends(get_session)):
    item = DictItem(**body.model_dump())
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


@router.put("/items/{item_id}", response_model=DictItemOut)
async def update_item(item_id: int, body: DictItemUpdate, session: AsyncSession = Depends(get_session)):
    item = await session.get(DictItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="字典项不存在")
    for k, v in body.model_dump().items():
        setattr(item, k, v)
    await session.commit()
    await session.refresh(item)
    return item


@router.delete("/items/{item_id}")
async def delete_item(item_id: int, session: AsyncSession = Depends(get_session)):
    item = await session.get(DictItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="字典项不存在")
    await session.delete(item)
    await session.commit()
    return {"message": "ok"}


@router.put("/items/{item_id}/status", response_model=DictItemOut)
async def update_item_status(item_id: int, body: StatusUpdate, session: AsyncSession = Depends(get_session)):
    item = await session.get(DictItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="字典项不存在")
    item.status = body.status
    await session.commit()
    await session.refresh(item)
    return item
