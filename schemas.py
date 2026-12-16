from pydantic import BaseModel, Field, field_validator


class ChatCreate(BaseModel):
    title: str = Field(max_length=200)

class MessageCreate(BaseModel):
    content: str
    role: str

    @field_validator("role")
    @classmethod
    def validate_role(cls, value):
        if value not in ("user", "assistant"):
            raise ValueError("Role must be 'user' or 'assistant'")
        return value

class AskRequest(BaseModel):
    question: str

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):
        if not value.strip():
            raise ValueError("Question cannot be empty")
        return value.strip()
