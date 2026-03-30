from datetime import datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class ProcessStepIn(CamelModel):
    seq: int
    name: str
    device: str | None = None
    temperature: str | None = None
    pressure: str | None = None
    duration: int = 0
    material: str | None = None
    remark: str | None = None


class ProcessStepOut(CamelModel):
    id: str
    process_id: str
    seq: int
    name: str
    device: str | None = None
    temperature: str | None = None
    pressure: str | None = None
    duration: int
    material: str | None = None
    remark: str | None = None

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class ProcessCreate(CamelModel):
    code: str
    name: str
    product_name: str | None = None
    category: str | None = None
    status: str = "草稿"
    version: str | None = None
    remark: str | None = None
    steps: list[ProcessStepIn] = []


class ProcessUpdate(ProcessCreate):
    pass


class ProcessOut(CamelModel):
    id: str
    code: str
    name: str
    product_name: str | None = None
    category: str | None = None
    total_time: int
    status: str
    version: str | None = None
    remark: str | None = None
    created_at: datetime
    updated_at: datetime
    steps: list[ProcessStepOut] = []

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class ProcessListOut(CamelModel):
    """Process list item without steps."""
    id: str
    code: str
    name: str
    product_name: str | None = None
    category: str | None = None
    total_time: int
    status: str
    version: str | None = None
    remark: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
