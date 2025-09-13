import src.service.state_service as state_service
import src.model.state_model as state_model

import src.service.states_order_service as states_order_service
import src.model.states_order_model as states_order_model

from src.config.dependencies import get_database_session

from fastapi import APIRouter, Depends, HTTPException, Query, status

from sqlalchemy.orm import Session

router = APIRouter(prefix="/states", tags=["state"])


@router.post(
    "/", response_model=state_model.StateResponse, status_code=status.HTTP_201_CREATED
)
def create_state(
    state: state_model.StateCreate, db: Session = Depends(get_database_session)
):
    """Create a new state"""
    return state_service.create_state(state, db)


@router.get("/", response_model=list[state_model.StateResponse])
def get_states(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(1000, ge=1, le=1000, description="Number of records to return"),
    active_only: bool = Query(
        False, description="Return only active rules (not soft deleted)"
    ),
    db: Session = Depends(get_database_session),
):
    """Get all states"""
    results = state_service.get_states(
        skip=skip, limit=limit, active_only=active_only, db=db
    )
    results = [row for row in results]
    return results


@router.get("/order", response_model=states_order_model.StatesOrderResponse)
def get_states_order(db: Session = Depends(get_database_session)):
    """Get the current order of states (there should be only one row)"""
    result = states_order_service.get_states_order(db)
    if not result:
        # create a default empty order if none exists
        states = state_service.get_states(0, 1000, False, db)  # ensure states exist
        if not states:
            result = states_order_service.create_states_order(
                states_order_model.StatesOrderCreate(order=[]), db
            )
        else:
            state_ids = [state.id for state in states]
            result = states_order_service.create_states_order(
                states_order_model.StatesOrderCreate(order=state_ids), db
            )
    return {
        **result.__dict__,
        "order": [
            state_service.get_state(int(state_id), db).name
            for state_id in result.order.split(";")
            if state_id.strip()
        ],
    }


@router.get("/{state_id}", response_model=state_model.StateResponse)
def get_state(state_id: int, db: Session = Depends(get_database_session)):
    """Get a state by its ID"""
    result = state_service.get_state(state_id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"State with id {state_id} not found",
        )
    return result


@router.put(
    "/order",
    response_model=states_order_model.StatesOrderResponse,
)
def update_states_order(
    states_order_update: states_order_model.StatesOrderUpdate,
    db: Session = Depends(get_database_session),
):
    """Update the order of states (there should be only one row)"""
    result = states_order_service.update_states_order(states_order_update, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="States order not found",
        )
    return result


@router.put("/{state_id}", response_model=state_model.StateResponse)
def update_state(
    state_id: int,
    state_update: state_model.StateUpdate,
    db: Session = Depends(get_database_session),
):
    """Update an existing state"""
    result = state_service.update_state(state_id, state_update, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"State with id {state_id} not found",
        )
    return result


@router.delete("/{state_id}", response_model=state_model.StateResponse)
def delete_state(state_id: int, db: Session = Depends(get_database_session)):
    """Soft delete a state by setting its disabled_at timestamp"""
    result = state_service.delete_state(state_id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"State with id {state_id} not found",
        )
    return result


@router.patch("/{state_id}/restore", response_model=state_model.StateResponse)
def restore_state(state_id: int, db: Session = Depends(get_database_session)):
    """Restore a soft-deleted state by clearing its disabled_at timestamp"""
    result = state_service.restore_state(state_id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"State with id {state_id} not found",
        )
    return result
