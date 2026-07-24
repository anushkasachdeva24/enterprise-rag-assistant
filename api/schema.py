from typing import List

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text")


class AskRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        description="User question"
    )
    history: List[ChatMessage] = Field(
        default_factory=list,
        description="Prior conversation turns, oldest to newest, excluding `query`"
    )


class AskResponse(BaseModel):
    answer: str
    retrieved_chunks: int
    response_time: float
    sources: List[str]