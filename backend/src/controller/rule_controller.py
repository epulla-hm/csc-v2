import os
import shutil
import tempfile
from typing import List, Optional

import src.service.rule_service as rule_service
import src.model.rule_model as rule_model

from src.config.dependencies import get_database_session

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File

from sqlalchemy.orm import Session


router = APIRouter(prefix="/rules", tags=["rules"])


@router.post(
    "/", response_model=rule_model.RuleResponse, status_code=status.HTTP_201_CREATED
)
def create_rule(
    rule: rule_model.RuleCreate, db: Session = Depends(get_database_session)
):
    """Create a new rule"""
    return rule_service.create_rule(rule, db)


@router.get("/", response_model=List[rule_model.RuleResponse])
def get_rules(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(1000, ge=1, le=1000, description="Number of records to return"),
    active_only: bool = Query(
        False, description="Return only active rules (not soft deleted)"
    ),
    parent_rule_id: Optional[int] = Query(None, description="Filter by parent rule ID"),
    db: Session = Depends(get_database_session),
):
    """Get all rules with optional filtering"""
    results = rule_service.get_rules(
        skip=skip,
        limit=limit,
        active_only=active_only,
        parent_rule_id=parent_rule_id,
        db=db,
    )
    results = [row for row in results]
    return results


@router.get("/{rule_id}", response_model=rule_model.RuleResponse)
def get_rule(rule_id: int, db: Session = Depends(get_database_session)):
    """Get a specific rule by ID"""
    result = rule_service.get_rule(rule_id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule with id {rule_id} not found",
        )
    return result


@router.get("/{rule_id}/path")
def get_rule(rule_id: int, db: Session = Depends(get_database_session)):
    """Get a specific rule by ID"""
    result = rule_service.get_rule(rule_id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule with id {rule_id} not found",
        )
    return rule_service.get_rules_path(rule_id, db)


@router.put("/{rule_id}", response_model=rule_model.RuleResponse)
def update_rule(
    rule_id: int,
    rule_update: rule_model.RuleUpdate,
    db: Session = Depends(get_database_session),
):
    """Update a specific rule"""
    result = rule_service.update_rule(rule_id, rule_update, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule with id {rule_id} not found",
        )
    return result


@router.delete("/{rule_id}", response_model=rule_model.RuleResponse)
def delete_rule(
    rule_id: int,
    db: Session = Depends(get_database_session),
):
    """Delete a rule (soft delete)"""
    result = rule_service.delete_rule(rule_id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule with id {rule_id} not found",
        )
    return result


@router.patch("/{rule_id}/restore", response_model=rule_model.RuleResponse)
def restore_rule(
    rule_id: int,
    db: Session = Depends(get_database_session),
):
    """Restore a soft-deleted rule"""
    result = rule_service.restore_rule(rule_id, db)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule with id {rule_id} not found",
        )
    return result


@router.post("/load")
def load_rules_from_files(
    files: List[UploadFile] = File(...), db: Session = Depends(get_database_session)
):
    results = rule_model.LoadRulesResult()
    allowed_extensions = {".yaml", ".yml", ".csv"}
    for file in files:
        # Check file extension
        file_extension = (
            file.filename.lower().split(".")[-1] if "." in file.filename else ""
        )
        if f".{file_extension}" not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} has unsupported format. Only YAML (.yaml, .yml) and CSV (.csv) files are allowed.",
            )

        try:
            # Create a temporary file that gets auto-cleaned up
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=os.path.splitext(file.filename)[1]
            ) as temp_file:
                shutil.copyfileobj(file.file, temp_file)
                temp_filename = temp_file.name

                if file_extension in ["yaml", "yml"]:
                    print(
                        f"Processing YAML file {file.filename} (temp file {temp_filename}):"
                    )
                    _results = rule_service.load_rules_from_yaml(temp_filename, db=db)
                    results.successful_loaded_rules_count += (
                        _results.successful_loaded_rules_count
                    )
                    results.failed_loaded_rules_count += (
                        _results.failed_loaded_rules_count
                    )
                    results.successful_loaded_states_count += (
                        _results.successful_loaded_states_count
                    )
                    results.failed_loaded_states_count += (
                        _results.failed_loaded_states_count
                    )
                    results.rule_errors.extend(_results.rule_errors)
                    results.state_errors.extend(_results.state_errors)

                elif file_extension == "csv":
                    print(f"Processing CSV file {file.filename}:")
                    # TODO: Process CSV data

        except Exception as e:
            print("Error processing file:", e)
            raise HTTPException(status_code=500, detail="Something went wrong")
        finally:
            file.file.close()
    return results
