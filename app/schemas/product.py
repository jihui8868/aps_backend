from datetime import datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class ProductCreate(CamelModel):
    code: str
    name: str
    cas_no: str | None = None
    category: str | None = None
    spec: str | None = None
    unit: str | None = None
    density: str | None = None
    flash_point: str | None = None
    storage_condition: str | None = None
    hazard_level: str | None = None
    remark: str | None = None


class ProductUpdate(ProductCreate):
    pass


class ProductOut(CamelModel):
    id: str
    code: str
    name: str
    cas_no: str | None = None
    category: str | None = None
    spec: str | None = None
    unit: str | None = None
    density: str | None = None
    flash_point: str | None = None
    storage_condition: str | None = None
    hazard_level: str | None = None
    remark: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
