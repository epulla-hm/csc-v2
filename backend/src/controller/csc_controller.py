from fastapi import APIRouter, Depends, HTTPException, status, Query

import src.service.csc_service as csc_service

from src.config.dependencies import get_database_session


router = APIRouter(prefix="/csc", tags=["csc"])


@router.post("/by_los_id/{los_id}")
def check(los_id: int, db=Depends(get_database_session)):
    results = csc_service.check_csc_by_los_id(los_id, db)
    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No CSC rules evaluated to True for los_id {los_id}",
        )
    return results
