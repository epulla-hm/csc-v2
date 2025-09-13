import json
from typing import Optional, Union
from datetime import datetime

from pydantic import BaseModel, field_validator


class CscHistoryResultBase(BaseModel):
    lp_app_id: Optional[int]
    results: Optional[str]
    trigger_type: Optional[str]  # e.g., 'by_los_id', 'by_origination_date'


class CscHistoryResultCreate(CscHistoryResultBase):
    pass


class CscHistoryResultResponse(CscHistoryResultBase):
    id: int
    created_at: datetime
    results: Optional[Union[str, dict]]

    @field_validator("trigger_type", mode="before")
    @classmethod
    def validate_trigger_type(cls, value):
        if value.value not in ["by_los_id", "by_origination_date"]:
            raise ValueError(f"Invalid trigger_type {value}")
        return value

    @field_validator("results", mode="before")
    @classmethod
    def parse_results(cls, value):
        if value and isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return {}
        return value

    class Config:
        from_attributes = True
