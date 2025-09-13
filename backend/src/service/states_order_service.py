from src.db.models import StatesOrder
import src.model.states_order_model as states_order_model

from sqlalchemy import select
from sqlalchemy.orm import Session


def get_states_order(db: Session):
    """Retrieve the current order of states (there should be only one row)"""
    return db.execute(select(StatesOrder)).scalars().first()


def create_states_order(data: states_order_model.StatesOrderCreate, db: Session):
    """Create a new state order (there should be only one row)"""
    if get_states_order(db):
        return None  # Prevent creating multiple state orders
    db_state_order = StatesOrder(**data.dict())
    db.add(db_state_order)
    db.commit()
    db.refresh(db_state_order)
    return db_state_order


def update_states_order(data: states_order_model.StatesOrderUpdate, db: Session):
    """Update the order of states (there should be only one row)"""
    result = get_states_order(db)
    if not result:
        return create_states_order(data, db)

    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(result, key, value)

    db.commit()
    db.refresh(result)
    return result
