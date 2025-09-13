from typing import Optional
from datetime import datetime

from pydantic import BaseModel


class StateBase(BaseModel):
    name: Optional[str]
    description: Optional[str] = None


class StateCreate(StateBase):
    pass


class StateUpdate(StateBase):
    disabled_at: Optional[datetime] = None


class StateResponse(StateBase):
    id: int
    created_at: datetime
    updated_at: datetime
    disabled_at: Optional[datetime] = None

    class Config:
        from_attributes = True
