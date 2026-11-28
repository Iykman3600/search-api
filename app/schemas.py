import uuid
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

NonBlank = Annotated[str, Field(min_length=1)]
LowercaseEmail = Annotated[EmailStr, AfterValidator(str.lower)]


class InputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class OutputModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ClientCreate(InputModel):
    first_name: Annotated[NonBlank, Field(max_length=100)]
    last_name: Annotated[NonBlank, Field(max_length=100)]
    email: LowercaseEmail
    description: str | None = None
    social_links: list[NonBlank] = []


class ClientRead(OutputModel):
    id: uuid.UUID
    first_name: str
    last_name: str
    email: str
    description: str | None
    social_links: list[str]
    created_at: datetime
