from typing import Any

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class ScheduleCreate(CamelModel):
    run_time: str
    stats: dict[str, Any]
    schedule: list[Any]
    order_count: int
    late_count: int


class ScheduleOut(CamelModel):
    id: int
    run_time: str
    stats: dict[str, Any]
    schedule: list[Any]
    order_count: int
    late_count: int

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
