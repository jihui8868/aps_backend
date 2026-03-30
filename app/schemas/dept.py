from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class DeptCreate(CamelModel):
    code: str
    name: str
    parent_id: str | None = None
    manager: str | None = None
    phone: str | None = None
    sort: int = 0
    status: str = "启用"
    remark: str | None = None


class DeptUpdate(DeptCreate):
    pass


class DeptOut(CamelModel):
    id: str
    code: str
    name: str
    parent_id: str | None = None
    manager: str | None = None
    phone: str | None = None
    sort: int
    status: str
    remark: str | None = None
    created_at: datetime
    children: list[Any] = []

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
