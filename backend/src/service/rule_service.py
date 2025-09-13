from typing import TypedDict, List
from datetime import datetime, timezone

from src.db.models import Rule
import src.model.rule_model as rule_model

import src.service.state_service as state_service
import src.model.state_model as state_model

import src.service.states_order_service as states_order_service
import src.model.states_order_model as states_order_model

from sqlalchemy import select, desc
from sqlalchemy.orm import Session

import yaml


def create_rule(data: rule_model.RuleCreate, db: Session) -> Rule:
    """Create a new rule"""
    result = Rule(**data.dict())
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def get_rule(rule_id: int, db: Session):
    """Retrieve a rule by its ID"""
    return db.execute(select(Rule).where(Rule.id == rule_id)).scalars().first()


def get_rules(
    skip: int = 0,
    limit: int = 1000,
    active_only: bool = False,
    parent_rule_id: int = None,
    db: Session = None,
):
    """Retrieve a list of rules with pagination"""
    query = select(Rule)

    if parent_rule_id is not None:
        query = query.where(Rule.parent_rule_id == parent_rule_id)
    if active_only:
        query = query.where(Rule.disabled_at == None)

    return [
        row
        for row in db.execute(
            query.order_by(desc(Rule.created_at)).offset(skip).limit(limit)
        )
        .scalars()
        .all()
    ]


def get_parent_rules(db: Session) -> List[Rule]:
    """Retrieve all parent rules (rules without a parent_rule_id)"""
    return [
        row
        for row in db.execute(
            select(Rule)
            .where(Rule.parent_rule_id == None)
            .order_by(desc(Rule.created_at))
        )
        .scalars()
        .all()
    ]


def get_rules_path(rule_id: int, db: Session) -> List[Rule]:
    """Retrieve the path of rules from the given rule up to the root"""
    path = []
    current_rule = get_rule(rule_id, db)
    while current_rule:
        path.append(current_rule)
        if current_rule.parent_rule_id is None:
            break
        current_rule = get_rule(current_rule.parent_rule_id, db)
    path.reverse()  # Optional: to have the root first
    return path


def update_rule(rule_id: int, data: rule_model.RuleUpdate, db: Session):
    """Update an existing rule"""
    result = get_rule(rule_id, db)
    if not result:
        return None

    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(result, key, value)

    db.commit()
    db.refresh(result)
    return result


def delete_rule(rule_id: int, db: Session):
    """Soft delete a rule by setting its disabled_at timestamp"""
    return update_rule(
        rule_id, rule_model.RuleUpdate(disabled_at=datetime.now(timezone.utc)), db
    )


def restore_rule(rule_id: int, db: Session):
    """Restore a soft-deleted rule by setting its disabled_at to None"""
    return update_rule(rule_id, rule_model.RuleUpdate(disabled_at=None), db)


def load_rules_from_yaml(filename: str, db: Session) -> rule_model.LoadRulesResult:
    """Load rules from a YAML file and store them in the database"""
    results = rule_model.LoadRulesResult()

    with open(filename, "r") as file:
        rules_data = yaml.safe_load(file)

    states = rules_data.get("states", [])

    state_count = 0
    if states:
        created_states = []
        for state in states:
            created_state = state_service.create_state(
                state_model.StateCreate(name=state, description=state), db
            )
            if not created_state:
                results.failed_loaded_states_count += 1
                results.state_errors.append(
                    {"state": state, "error": "State already exists"}
                )
            else:
                results.successful_loaded_states_count += 1
                state_count += 1
                created_states.append(created_state)
        created_states_order = states_order_service.update_states_order(
            states_order_model.StatesOrderUpdate(
                order=[state.id for state in created_states]
            ),
            db,
        )

    def _create_rule(rule_name, rule_definition, db, parent_id=None):
        try:
            created_rule = create_rule(
                rule_model.RuleCreate(
                    name=rule_name,
                    rule=rule_definition.get("rule", ""),
                    state=rule_definition.get("state", ""),
                    only=rule_definition.get("only", ""),
                    ignore=rule_definition.get("ignore", ""),
                    when=rule_definition.get("when", ""),
                    debug=rule_definition.get("debug", "false"),
                    parent_rule_id=parent_id,
                ),
                db,
            )
            results.successful_loaded_rules_count += 1
            if "rules" in rule_definition:
                for child_rule_name, child_rule in rule_definition["rules"].items():
                    _create_rule(
                        child_rule_name, child_rule, db, parent_id=created_rule.id
                    )
        except Exception as e:
            results.failed_loaded_rules_count += 1
            results.rule_errors.append({"rule": rule_name, "error": str(e)})

    for rule_name, rule_definition in rules_data.get("rules", {}).items():
        _create_rule(rule_name, rule_definition, db)

    return results
