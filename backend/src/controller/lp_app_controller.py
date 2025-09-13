from typing import Union

import src.model.lp_app_model as lp_app_model
import src.model.csc_history_result_model as csc_history_result_model
import src.service.lp_app_service as lp_app_service
import src.service.csc_history_result_service as csc_history_result_service

from src.config.dependencies import get_database_session

from fastapi import APIRouter, Depends, HTTPException, Query, status

from sqlalchemy.orm import Session

router = APIRouter(prefix="/apps", tags=["app"])


@router.post(
    "/", response_model=lp_app_model.LpAppResponse, status_code=status.HTTP_201_CREATED
)
def create_lp_app(
    lp_app: lp_app_model.LpAppCreate, db: Session = Depends(get_database_session)
):
    """Create a new LpApp"""
    return lp_app_service.create_lp_app(lp_app, db)


@router.get("/", response_model=list[lp_app_model.LpAppResponse])
def get_lp_apps(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(1000, ge=1, le=1000, description="Number of records to return"),
    db: Session = Depends(get_database_session),
):
    """Get all LpApps"""
    results = lp_app_service.get_lp_apps(skip=skip, limit=limit, db=db)
    results = [row for row in results]
    return results


@router.get("/{id}", response_model=lp_app_model.LpAppResponse)
def get_lp_app(id: Union[str, int], db: Session = Depends(get_database_session)):
    """Get a LpApp by its ID"""
    if isinstance(id, int) or id.isdigit():
        id = int(id)
    result = lp_app_service.get_lp_app(id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LpApp with id {id} not found",
        )
    return result


@router.get(
    "/{id}/csc_results",
    response_model=list[csc_history_result_model.CscHistoryResultResponse],
)
def get_lp_app_csc_results(
    id: Union[str, int],
    # include_results: bool = Query(
    #     True, description="Whether to include the results field in the response"
    # ),
    db: Session = Depends(get_database_session),
):
    """Get all CscHistoryResults for a LpApp (los_id, lms_id or crb_id)"""
    if isinstance(id, int) or id.isdigit():
        id = int(id)
    lp_app = lp_app_service.get_lp_app(id, db)
    if not lp_app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LpApp with id {id} not found",
        )
    result = csc_history_result_service.get_csc_history_results_by_los_id(
        lp_app.los_id, db=db
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No CscHistoryResults found for LpApp with id {id}",
        )
    # if include_results:
    #     result = [
    #         csc_history_result_model.CscHistoryResultResponse.from_orm(r)
    #         for r in result
    #     ]
    return result


@router.put("/{id}", response_model=lp_app_model.LpAppResponse)
def update_lp_app(
    id: Union[str, int],
    lp_app_update: lp_app_model.LpAppUpdate,
    db: Session = Depends(get_database_session),
):
    """Update an existing LpApp"""
    result = lp_app_service.update_lp_app(id, lp_app_update, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LpApp with id {id} not found",
        )
    return result
