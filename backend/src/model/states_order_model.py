from typing import Optional, List, Union
from datetime import datetime

from pydantic import BaseModel, field_validator


class StatesOrderResponse(BaseModel):
    id: int
    order: Optional[List[str]] = None
    created_at: datetime
    updated_at: datetime

    # @field_validator("order", mode="before")
    # @classmethod
    # def parse_order(cls, v):
    #     if v is None:
    #         return None
    #     if isinstance(v, str):
    #         # Split by comma and strip whitespace
    #         return [int(item.strip()) for item in v.split(";") if item.strip()]
    #     if isinstance(v, list):
    #         return v
    #     return v


class StatesOrderCreate(BaseModel):
    order: Optional[Union[str, List[int]]] = None

    @field_validator("order", mode="before")
    @classmethod
    def parse_order(cls, v):
        if v is None:
            return None
        if isinstance(v, list):
            # Join list into comma-separated string
            return ";".join(map(str, v))
        return v


class StatesOrderUpdate(StatesOrderCreate):
    pass
