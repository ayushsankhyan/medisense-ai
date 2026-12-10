from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)

    @field_validator("question")
    @classmethod
    def question_must_contain_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Question cannot be blank.")
        return value


class ChatSource(BaseModel):
    page_number: int
    excerpt: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource]


class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime
    sources: list[ChatSource] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
