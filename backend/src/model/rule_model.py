from typing import Optional, Union, TypedDict, List
from datetime import datetime

from src.utils.array import flatten

from pydantic import BaseModel, field_validator


class RuleBase(BaseModel):
    name: Optional[str] = None
    rule: Optional[Union[str, list]] = None
    state: Optional[str] = None
    only: Optional[Union[str, list]] = None
    ignore: Optional[Union[str, list]] = None
    when: Optional[str] = None
    debug: Optional[Union[str, bool]] = "false"
    parent_rule_id: Optional[int] = None

    @field_validator("rule", "only", "ignore", mode="before")
    @classmethod
    def parse_lists_to_string(cls, v):
        if not v:
            return None
        if isinstance(v, list):
            v = flatten(v)
            return ";".join(v)
        return v

    @field_validator("state", mode="before")
    @classmethod
    def parse_state(cls, v):
        if not v:
            return None
        return v

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, v):
        if not v:
            return "false"
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, str):
            v_lower = v.lower()
            if v_lower in ["true", "1", "yes"]:
                return "true"
        return "false"


class RuleCreate(RuleBase):
    pass


class RuleUpdate(RuleBase):
    disabled_at: Optional[datetime] = None


class RuleResponse(RuleBase):
    id: int
    created_at: datetime
    updated_at: datetime
    disabled_at: Optional[datetime] = None

    class Config:
        from_attributes = True

    @field_validator("rule", "only", "ignore", mode="before")
    @classmethod
    def parse_lists_to_string(cls, v):
        if not v:
            return None
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            return v.split(";")
        return v

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, v):
        if not v:
            return False
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            v_lower = v.lower()
            if v_lower in ["true", "1", "yes"]:
                return True
        return False


class LoadRulesResult(BaseModel):
    successful_loaded_rules_count: int = 0
    failed_loaded_rules_count: int = 0
    successful_loaded_states_count: int = 0
    failed_loaded_states_count: int = 0
    rule_errors: List[dict] = []
    state_errors: List[dict] = []
