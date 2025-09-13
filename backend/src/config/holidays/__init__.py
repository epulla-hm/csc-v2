import os
import yaml
from functools import lru_cache


@lru_cache()
def load_holidays():
    return load_federal_banking_holidays() + load_company_holidays()


@lru_cache()
def load_federal_banking_holidays():
    file_path = os.path.join(os.path.dirname(__file__), "federal_banking_holidays.yaml")
    with open(file_path) as file:
        return yaml.load(file, Loader=yaml.FullLoader)


@lru_cache()
def load_company_holidays():
    file_path = os.path.join(os.path.dirname(__file__), "company_holidays.yaml")
    with open(file_path) as file:
        return yaml.load(file, Loader=yaml.FullLoader)
