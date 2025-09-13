import os

import src.service.rule_service as rule_service

from sqlalchemy.orm import Session


def seed_db(db: Session):
    """Seed the database with initial data from rules.yaml"""

    yaml_file_paths = [
        "src/db/seed_data/pricing_segment.yml",
        "src/db/seed_data/los.yml",
    ]
    for path in yaml_file_paths:
        if os.path.exists(path):
            rule_service.load_rules_from_yaml(path, db)
        else:
            print(f"Warning: {path} does not exist. Skipping.")
