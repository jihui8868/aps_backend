from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_session
from app.models.order import Order
from app.schemas.order import OrderCreate, OrderOut, OrderUpdate

router = APIRouter(prefix="/orders", tags=["订单管理"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[OrderOut])
async def list_orders(
    search: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(Order)
    if search:
        q = q.where(or_(Order.code.contains(search), Order.product_name.contains(search), Order.customer.contains(search)))
    if priority:
        q = q.where(Order.priority == priority)
    if status:
        q = q.where(Order.status == status)
    q = q.order_by(Order.created_at.desc())
    result = await session.execute(q)
    return result.scalars().all()


@router.post("", response_model=OrderOut)
async def create_order(body: OrderCreate, session: AsyncSession = Depends(get_session)):
    order = Order(**body.model_dump())
    session.add(order)
    await session.commit()
    await session.refresh(order)
    return order


@router.put("/{order_id}", response_model=OrderOut)
async def update_order(order_id: str, body: OrderUpdate, session: AsyncSession = Depends(get_session)):
    order = await session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    for k, v in body.model_dump().items():
        setattr(order, k, v)
    await session.commit()
    await session.refresh(order)
    return order


@router.delete("/{order_id}")
async def delete_order(order_id: str, session: AsyncSession = Depends(get_session)):
    order = await session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    await session.delete(order)
    await session.commit()
    return {"message": "ok"}
