import uuid
from dataclasses import dataclass

@dataclass(frozen=True)
class UsersDTO:
    id: uuid.UUID
    username:str
    phone_number:int

@dataclass(frozen=True)
class UsersContextDTO:
    id:uuid.UUID
    context: str
    summaries:str