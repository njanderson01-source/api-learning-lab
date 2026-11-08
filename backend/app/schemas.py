"""Request and response models for the API."""

from typing import Optional

from pydantic import BaseModel, Field, field_validator


class HealthResponse(BaseModel):
    status: str
    message: str


class ExplainRequest(BaseModel):
    """Only a question — keep the contract simple for beginners."""

    question: str = Field(..., max_length=2000)

    @field_validator("question")
    @classmethod
    def question_must_be_meaningful(cls, value: str) -> str:
        if value is None:
            raise ValueError("Please include a question.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(
                "Your question is empty. Type something like: What is an API endpoint?"
            )
        if len(cleaned) > 2000:
            raise ValueError("Please keep your question under 2000 characters.")
        return cleaned


class ExplainResponse(BaseModel):
    answer: str
    model_requested: str


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
