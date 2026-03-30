from datetime import datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class UserCreate(CamelModel):
    username: str
    password: str
    real_name: str
    role: str | None = None
    department: str | None = None
    phone: str | None = None
    email: str | None = None
    status: str = "启用"
    remark: str | None = None


class UserUpdate(CamelModel):
    username: str
    real_name: str
    role: str | None = None
    department: str | None = None
    phone: str | None = None
    email: str | None = None
    status: str = "启用"
    remark: str | None = None


class UserOut(CamelModel):
    id: str
    username: str
    real_name: str
    role: str | None = None
    department: str | None = None
    phone: str | None = None
    email: str | None = None
    status: str
    created_at: datetime
    last_login: datetime | None = None
    remark: str | None = None

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class StatusUpdate(CamelModel):
    status: str
