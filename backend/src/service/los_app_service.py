from src.repository.los.los_app_dao import LosAppDao

import src.model.lp_app_model as lp_app_model

import src.service.lp_app_service as lp_app_service

from sqlalchemy.orm import Session


def get_los_app_dao(los_id: int, db: Session):
    """Retrieve a LosAppDao by its los_id"""
    lp_app = lp_app_service.get_lp_app_by_los_id(los_id, db)
    if not lp_app:
        lp_app = lp_app_service.create_lp_app(
            lp_app_model.LpAppCreate(los_id=los_id), db
        )
    los_app = LosAppDao(lp_app)
    if not lp_app.payoff_uid or not lp_app.application_id:
        los_dao = LosAppDao(lp_app)
        data = lp_app_model.LpAppUpdate(
            los_id=lp_app.los_id,
            application_id=los_dao.get("cf130"),
            payoff_uid=los_dao.get("cf696"),
        )

        update_data = data.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(lp_app, key, value)

        db.commit()
        db.refresh(lp_app)
    return los_app


def get_los_app_general_info(los_id: int, db: Session):
    """Retrieve general info about a LOS application by its los_id"""
    los_app = get_los_app_dao(los_id, db)
    return los_app.loan


def get_los_app_custom_fields(los_id: int, db: Session):
    los_app = get_los_app_dao(los_id, db)
    return los_app.custom_fields
