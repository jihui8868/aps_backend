from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_session
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductOut, ProductUpdate

router = APIRouter(prefix="/products", tags=["产品管理"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[ProductOut])
async def list_products(
    search: str | None = None,
    category: str | None = None,
    hazard_level: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(Product)
    if search:
        q = q.where(or_(Product.code.contains(search), Product.name.contains(search)))
    if category:
        q = q.where(Product.category == category)
    if hazard_level:
        q = q.where(Product.hazard_level == hazard_level)
    q = q.order_by(Product.created_at.desc())
    result = await session.execute(q)
    return result.scalars().all()


@router.post("", response_model=ProductOut)
async def create_product(body: ProductCreate, session: AsyncSession = Depends(get_session)):
    product = Product(**body.model_dump())
    session.add(product)
    await session.commit()
    await session.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductOut)
async def update_product(product_id: str, body: ProductUpdate, session: AsyncSession = Depends(get_session)):
    product = await session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")
    for k, v in body.model_dump().items():
        setattr(product, k, v)
    await session.commit()
    await session.refresh(product)
    return product


@router.delete("/{product_id}")
async def delete_product(product_id: str, session: AsyncSession = Depends(get_session)):
    product = await session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")
    await session.delete(product)
    await session.commit()
    return {"message": "ok"}
