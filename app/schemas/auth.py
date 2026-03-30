from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(CamelModel):
    access_token: str
    token_type: str = "bearer"


class UserInfo(CamelModel):
    id: str
    username: str
    real_name: str
    role: str | None = None
    department: str | None = None
    phone: str | None = None
    email: str | None = None
    status: str
