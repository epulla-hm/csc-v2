import enum

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()


class Rule(Base):
    """SQLAlchemy model for the Rule entity (DAO)"""

    __tablename__ = "rule"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, index=True)
    rule = Column(String)
    state = Column(String, nullable=True)
    only = Column(String, nullable=True)
    ignore = Column(String, nullable=True)
    when = Column(String, nullable=True)
    debug = Column(String, server_default="false")
    parent_rule_id = Column(Integer, ForeignKey("rule.id"), nullable=True, index=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    disabled_at = Column(DateTime, nullable=True)

    # Self-referential relationship for linked list structure
    parent = relationship("Rule", remote_side=[id], backref="children")

    def __repr__(self):
        return f"<Rule(id={self.id}, name={self.name}, rule={self.rule}, state={self.state}, only={self.only}, ignore={self.ignore}, when={self.when}, debug={self.debug}, parent_rule_id={self.parent_rule_id}), created_at={self.created_at}, updated_at={self.updated_at}, disabled_at={self.disabled_at})>"


class State(Base):
    """SQLAlchemy model for the State entity (DAO)"""

    __tablename__ = "state"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True)
    description = Column(String, server_default="")
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    disabled_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<State(id={self.id}, name={self.name}, description={self.description}, created_at={self.created_at}, updated_at={self.updated_at}, disabled_at={self.disabled_at})>"


class StatesOrder(Base):
    """SQLAlchemy model for the StatesOrder entity (DAO)"""

    __tablename__ = "states_order"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order = Column(String)  # Comma-separated list of state names
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<StatesOrder(id={self.id}, order={self.order}, created_at={self.created_at}, updated_at={self.updated_at})>"


class LpApp(Base):
    """SQLAlchemy model for the LpApp entity (DAO)"""

    __tablename__ = "lp_app"

    id = Column(Integer, primary_key=True, autoincrement=True)
    los_id = Column(Integer, unique=True)
    application_id = Column(String, index=True)
    payoff_uid = Column(String, index=True)
    lms_id = Column(Integer, index=True, nullable=True)
    crb_id = Column(String, index=True, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<LpApp(id={self.id}, los_id={self.los_id}, application_id={self.application_id}, lms_id={self.lms_id}, crb_id={self.crb_id}, created_at={self.created_at}, updated_at={self.updated_at})>"


class TriggerType(enum.Enum):
    by_los_id = "by_los_id"
    by_origination_date = "by_origination_date"


class CscHistoryResult(Base):
    """
    SQLAlchemy model for the CscHistoryResult entity (DAO)
    """

    __tablename__ = "csc_history_result"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lp_app_id = Column(Integer, ForeignKey("lp_app.id"), index=True)
    results = Column(String)  # JSON-like string
    trigger_type = Column(
        SQLEnum(TriggerType), server_default=TriggerType.by_los_id.value, index=True
    )
    created_at = Column(DateTime, server_default=func.now(), index=True)

    lp_app = relationship("LpApp", backref="csc_results")

    def __repr__(self):
        return f"<CscHistoryResult(id={self.id}, lp_app_id={self.lp_app_id}, results={self.results}, trigger_type={self.trigger_type}, created_at={self.created_at})>"
