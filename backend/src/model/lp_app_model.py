from typing import Optional
from datetime import datetime

from pydantic import BaseModel


class LpAppBase(BaseModel):
    los_id: int
    application_id: Optional[str] = None
    payoff_uid: Optional[str] = None
    lms_id: Optional[int] = None
    crb_id: Optional[str] = None


class LpAppCreate(LpAppBase):
    pass


class LpAppUpdate(LpAppBase):
    pass


class LpAppResponse(LpAppBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
