from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class RoleCreate(CamelModel):
    code: str
    name: str
    description: str | None = None
    status: str = "启用"
    permissions: list[str] = []


class RoleUpdate(RoleCreate):
    pass


class RoleOut(CamelModel):
    id: str
    code: str
    name: str
    description: str | None = None
    status: str
    permissions: list[Any]
    user_count: int
    created_at: datetime

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
