import uuid
from datetime import datetime
from typing import Union, Optional

from pydantic import BaseModel, Field, field_validator


class UsersContextDTO(BaseModel):
    id: Optional[Union[uuid.UUID,int]] = None
    chat_history: Union[list, dict, None] = Field(default=None,description="User chat history")
    summary: Optional[str] = Field(default=None,description="User summary")

    class Config:
        from_attributes = True

class UsersDTO(BaseModel):
    id: Optional[Union[uuid.UUID,str]] = None
    user_id: int
    username: Optional[str] = None
    phone_number: Optional[int] = None
    role: str = "user"
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    context: Optional[UsersContextDTO] = None

    class Config:
        from_attributes = True

class UserMessageOutput(BaseModel):
    messages: list[str] = Field(
        min_length=1,
        description="Ordered Telegram message segments to send to the customer",
    )
    summary: str = Field(
        description="A concise summary of the customer's conversation",
    )
    transfer_to_manager: bool = Field(
        description="Whether a human manager must take over this conversation",
    )

    @field_validator("messages")
    @classmethod
    def require_nonempty_messages(cls, messages: list[str]) -> list[str]:
        normalized = [message.strip() for message in messages]
        if any(not message for message in normalized):
            raise ValueError("AI response message segments cannot be empty")
        return normalized

    class Config:
        from_attributes = True

def transform_to_dto(model:BaseModel,orm,dumping:bool = True)->Union[dict,BaseModel,type]:
    if dumping:
        return model.model_validate(orm).model_dump(mode="json")
    return model.model_validate(orm)