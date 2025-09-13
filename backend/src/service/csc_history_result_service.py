from src.db.models import CscHistoryResult

import src.model.csc_history_result_model as csc_history_result_model

from sqlalchemy import select, desc
from sqlalchemy.orm import Session


def create_csc_history_result(
    data: csc_history_result_model.CscHistoryResultCreate, db: Session = None
):
    """Create a new CscHistoryResult entry"""
    result = CscHistoryResult(**data.dict())
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def get_csc_history_results_by_los_id(
    los_id: int, db: Session = None
):
    """Retrieve CscHistoryResults by los_id"""
    return (
        db.execute(
            select(CscHistoryResult)
            .join(CscHistoryResult.lp_app)
            .where(CscHistoryResult.lp_app.has(los_id=los_id))
            .order_by(desc(CscHistoryResult.created_at))
        )
        .scalars()
        .all()
    )
