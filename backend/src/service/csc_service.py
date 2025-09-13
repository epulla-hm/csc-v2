import json
from typing import List

from src.db.models import Rule, TriggerType

from src.repository.los.los_app_dao import LosAppDao

import src.service.rule_service as rule_service
import src.service.lp_app_service as lp_app_service
import src.service.los_app_service as los_app_service
import src.service.csc_history_result_service as csc_history_result_service

import src.model.lp_app_model as lp_app_model
import src.model.csc_history_result_model as csc_history_result_model

from src.utils import functions
from src.utils.exception import exception_message_with_line_number

from sqlalchemy.orm import Session


def evaluate_rule(rule: Rule, los_app: LosAppDao):
    _functions = {
        name: func
        for name, func in functions.__dict__.items()
        if callable(func) and not name.startswith("__")
    }
    try:
        if rule.when:
            result = eval(rule.when, _functions, los_app)
            if result is not True:
                return "skipped"
    except Exception as e:
        return f"Exception Evaluating `when` Condition: `{rule.when}` - {type(e).__name__}::{e}. {exception_message_with_line_number(e)}"
    try:
        rules = rule.rule.split(";")
        if len(rules) > 1:
            failed_rules = []
            for r in rules:
                try:
                    result = eval(r, _functions, los_app)
                    if result is not True:
                        failed_rules.append(f"{r} -> {result} ")
                except Exception as e:
                    failed_rules.append(
                        f"Exception Evaluating Rule list item {r}: {type(e).__name__}::{e}"
                    )
            if failed_rules:
                result = "Rule list has not passed validation: " + " ".join(
                    failed_rules
                )
            else:
                result = True
        else:
            result = eval(rule.rule, _functions, los_app)
    except Exception as e:
        return f"Exception Evaluating `rule` Condition: `{rule.rule}` - {type(e).__name__}::{e}. {exception_message_with_line_number(e)}"
    return result


def evaluate_rules(rules: List[Rule], los_app: LosAppDao, db: Session):
    results = {}
    for rule in rules:
        if rule.rule:
            result = evaluate_rule(rule, los_app)
            results[rule.name] = result
        if rule.children:
            child_results = evaluate_rules(rule.children, los_app, db)
            results.update(child_results)
    return results


def check_csc_by_los_id(los_id: int, db: Session = None):
    """Check CSC rules by LOS ID"""
    lp_app = lp_app_service.get_lp_app(los_id, db)
    if not lp_app:
        lp_app = lp_app_service.create_lp_app(
            lp_app_model.LpAppCreate(los_id=los_id), db
        )
    los_app = los_app_service.get_los_app_dao(los_id, db)
    parent_rules = rule_service.get_parent_rules(db)

    results = evaluate_rules(parent_rules, los_app, db)
    if results:
        csc_history_result_service.create_csc_history_result(
            csc_history_result_model.CscHistoryResultCreate(
                lp_app_id=lp_app.id,
                results=json.dumps(results),
                trigger_type=TriggerType.by_los_id.value,
            ),
            db,
        )
    return results
