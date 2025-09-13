from typing import Union

from src.repository.los.los_app_dao import LosAppDao

from src.db.models import LpApp
import src.model.lp_app_model as lp_app_model

from sqlalchemy import select, desc
from sqlalchemy.orm import Session


def get_lp_app(id: Union[str, int], db: Session):
    """Retrieve a lp_app by its ID, but also allow lookup by los_id, lms_id, or crb_id"""
    if isinstance(id, str):
        return (
            get_lp_app_by_application_id(id, db)
            or get_lp_app_by_payoff_uid(id, db)
            or get_lp_app_by_crb_id(id, db)
        )
    return (
        get_lp_app_by_id(id, db)
        or get_lp_app_by_los_id(id, db)
        or get_lp_app_by_lms_id(id, db)
    )


def get_lp_app_by_id(lp_app_id: int, db: Session):
    """Retrieve a LpApp by primary key ID"""
    print("trying to get LpApp by id", lp_app_id)
    return db.execute(select(LpApp).where(LpApp.id == lp_app_id)).scalars().first()


def get_lp_app_by_los_id(los_id: int, db: Session):
    """Retrieve a LpApp by los_id"""
    print("trying to get LpApp by los_id", los_id)
    return db.execute(select(LpApp).where(LpApp.los_id == los_id)).scalars().first()


def get_lp_app_by_application_id(application_id: str, db: Session):
    """Retrieve a LpApp by application_id"""
    print("trying to get LpApp by application_id", application_id)
    return (
        db.execute(select(LpApp).where(LpApp.application_id == application_id))
        .scalars()
        .first()
    )


def get_lp_app_by_payoff_uid(payoff_uid: str, db: Session):
    """Retrieve a LpApp by payoff_uid"""
    print("trying to get LpApp by payoff_uid", payoff_uid)
    return (
        db.execute(select(LpApp).where(LpApp.payoff_uid == payoff_uid))
        .scalars()
        .first()
    )


def get_lp_app_by_lms_id(lms_id: int, db: Session):
    """Retrieve a LpApp by lms_id"""
    print("trying to get LpApp by lms_id", lms_id)
    return db.execute(select(LpApp).where(LpApp.lms_id == lms_id)).scalars().first()


def get_lp_app_by_crb_id(crb_id: str, db: Session):
    """Retrieve a LpApp by crb_id"""
    print("trying to get LpApp by crb_id", crb_id)
    return db.execute(select(LpApp).where(LpApp.crb_id == crb_id)).scalars().first()


def get_lp_apps(skip: int = 0, limit: int = 1000, db: Session = None):
    """Retrieve a list of LpApps with pagination"""
    query = select(LpApp)

    results = [
        row
        for row in db.execute(
            query.order_by(desc(LpApp.created_at)).offset(skip).limit(limit)
        )
        .scalars()
        .all()
    ]
    return results


def create_lp_app(data: lp_app_model.LpAppCreate, db: Session):
    """Create a new LpApp"""
    if db.execute(select(LpApp).where(LpApp.los_id == data.los_id)).scalars().first():
        return None  # Prevent creating duplicate LpApp
    db_lp_app = LpApp(**data.dict())
    db.add(db_lp_app)
    db.commit()
    db.refresh(db_lp_app)
    return db_lp_app


def update_lp_app(lp_app_id: int, data: lp_app_model.LpAppUpdate, db: Session):
    """Update an existing LpApp"""
    result = get_lp_app(lp_app_id, db)
    if not result:
        return None

    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(result, key, value)

    db.commit()
    db.refresh(result)
    return result
