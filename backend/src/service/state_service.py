from datetime import datetime, timezone

from src.db.models import State
import src.model.state_model as state_model

from sqlalchemy import select, desc
from sqlalchemy.orm import Session


def get_state_by_name(name: str, db: Session):
    """Retrieve a state by its name"""
    return db.execute(select(State).where(State.name == name)).scalars().first()


def get_state(state_id: int, db: Session):
    """Retrieve a state by its ID"""
    return db.execute(select(State).where(State.id == state_id)).scalars().first()


def create_state(data: state_model.StateCreate, db: Session):
    """Create a new state"""
    if db.execute(select(State).where(State.name == data.name)).scalars().first():
        return None  # Prevent creating duplicate state names
    db_state = State(**data.dict())
    db.add(db_state)
    db.commit()
    db.refresh(db_state)
    return db_state


def get_states(
    skip: int = 0, limit: int = 1000, active_only: bool = False, db: Session = None
):
    """Retrieve a list of states with pagination"""
    query = select(State)
    if active_only:
        query = query.where(State.disabled_at == None)
    results = [
        row
        for row in db.execute(
            query.order_by(desc(State.created_at)).offset(skip).limit(limit)
        )
        .scalars()
        .all()
    ]
    return results


def update_state(state_id: int, data: state_model.StateUpdate, db: Session):
    """Update an existing state"""
    result = get_state(state_id, db)
    if not result:
        return None

    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(result, key, value)

    db.commit()
    db.refresh(result)
    return result


def delete_state(state_id: int, db: Session):
    """Soft delete a state by setting its disabled_at timestamp"""
    return update_state(
        state_id, state_model.StateUpdate(disabled_at=datetime.now(timezone.utc)), db
    )


def restore_state(state_id: int, db: Session):
    """Restore a soft-deleted state by clearing its disabled_at timestamp"""
    return update_state(state_id, state_model.StateUpdate(disabled_at=None), db)
