from fastapi import APIRouter, Depends, HTTPException, status, Query

import src.service.los_app_service as los_app_service

from src.config.dependencies import get_database_session


router = APIRouter(prefix="/los", tags=["los"])


@router.get("/{los_id}/general_info")
def general_info(los_id: int, db=Depends(get_database_session)):
    results = los_app_service.get_los_app_general_info(los_id, db)
    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No general info found for los_id {los_id}",
        )
    return results


@router.get("/{los_id}/custom_fields")
def custom_fields(los_id: int, db=Depends(get_database_session)):
    results = los_app_service.get_los_app_custom_fields(los_id, db)
    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No custom fields found for los_id {los_id}",
        )
    return results
