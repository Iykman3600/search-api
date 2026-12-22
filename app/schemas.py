import uuid
from datetime import datetime
from typing import Annotated, Literal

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


class DocumentCreate(InputModel):
    title: Annotated[NonBlank, Field(max_length=200)]
    content: NonBlank


class DocumentRead(OutputModel):
    id: uuid.UUID
    client_id: uuid.UUID
    title: str
    content: str
    summary: str = Field(description="First two sentences of the content, at most ~300 chars.")
    created_at: datetime


class ClientResult(BaseModel):
    type: Literal["client"] = "client"
    score: float = Field(
        description="1.0 if the name or email matches, 0.5 if only the description."
    )
    client: ClientRead


class DocumentResult(BaseModel):
    type: Literal["document"] = "document"
    score: float = Field(
        description="Cosine similarity to the query (0-1), at least MIN_SIMILARITY."
    )
    document: DocumentRead


SearchResult = Annotated[ClientResult | DocumentResult, Field(discriminator="type")]


class AnswerRequest(InputModel):
    question: Annotated[NonBlank, Field(max_length=500)]
    client_id: uuid.UUID | None = None


class Citation(BaseModel):
    source: int = Field(description="The number used in the answer text, e.g. 1 for [1].")
    document_id: uuid.UUID
    client_id: uuid.UUID
    title: str
    similarity: float = Field(description="Cosine similarity of the cited passage to the question.")


class Answer(BaseModel):
    answered: bool
    answer: str
    citations: list[Citation]
