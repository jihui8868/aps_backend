from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class DictItemCreate(CamelModel):
    key: str
    category: str
    name: str
    sort: int = 0
    status: str = "启用"
    remark: str | None = None


class DictItemUpdate(DictItemCreate):
    pass


class DictItemOut(CamelModel):
    id: int
    key: str
    category: str
    name: str
    sort: int
    status: str
    remark: str | None = None

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class StatusUpdate(CamelModel):
    status: str


class CategoryOut(CamelModel):
    category: str
    count: int
