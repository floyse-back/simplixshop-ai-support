import uuid
from datetime import datetime
from typing import Union, Optional

from pydantic import BaseModel, Field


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
    message:str = Field(description="This Field need to send answer user")
    summary:str = Field(description="You need create summary user from next model it`s you summary about user")

    class Config:
        from_attributes = True

def transform_to_dto(model:BaseModel,orm,dumping:bool = True)->Union[dict,BaseModel,type]:
    if dumping:
        return model.model_validate(orm).model_dump(mode="json")
    return model.model_validate(orm)