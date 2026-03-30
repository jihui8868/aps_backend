from datetime import date, datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class DeviceCreate(CamelModel):
    code: str
    name: str
    type: str
    spec: str | None = None
    capacity: str | None = None
    workshop: str | None = None
    status: str = "运行中"
    install_date: date | None = None
    remark: str | None = None


class DeviceUpdate(DeviceCreate):
    pass


class DeviceOut(CamelModel):
    id: str
    code: str
    name: str
    type: str
    spec: str | None = None
    capacity: str | None = None
    workshop: str | None = None
    status: str
    install_date: date | None = None
    remark: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
