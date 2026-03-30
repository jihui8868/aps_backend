from datetime import date, datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class OrderCreate(CamelModel):
    code: str
    product_name: str
    quantity: float
    unit: str | None = None
    customer: str | None = None
    priority: str = "中"
    status: str = "待排产"
    order_date: date | None = None
    delivery_date: date | None = None
    remark: str | None = None


class OrderUpdate(OrderCreate):
    pass


class OrderOut(CamelModel):
    id: str
    code: str
    product_name: str
    quantity: float
    unit: str | None = None
    customer: str | None = None
    priority: str
    status: str
    order_date: date | None = None
    delivery_date: date | None = None
    remark: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
