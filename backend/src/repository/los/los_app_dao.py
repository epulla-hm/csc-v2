import json
from datetime import datetime, date
from functools import cached_property
from decimal import Decimal
from typing import Optional

from src.db.models import LpApp

from src.config.los.los_db import get_los_db

from src.utils.string import convert_to_snake_case, number_to_currency
from src.utils.functions import safe_to_float
import src.utils.date_expressions as date_expressions

from pytz import timezone


class LosAppDao:
    def __init__(self, lp_app: LpApp):
        self.lp_app = lp_app
        self.los_db_client = get_los_db()
        self.attributes = {}

    def __getitem__(self, key):
        if key not in dir(self) or key.startswith("__"):
            raise KeyError(key)
        return getattr(self, key)

    @cached_property
    def loan(self):
        return self.los_db_client.get_loan_info(self.lp_app.los_id)

    @cached_property
    def custom_fields(self):
        return self.los_db_client.get_loan_custom_fields(self.lp_app.los_id)

    @cached_property
    def portfolios(self):
        return self.los_db_client.get_loan_portfolios(self.loan_id)

    def get(self, key: str):
        if key.startswith("cf"):
            cf_number = key[2:]
            return next(
                (
                    cf["custom_field_value"]
                    for cf in self.custom_fields
                    if cf["custom_field_id"] == int(cf_number)
                ),
                None,
            )
        return self.loan.get(key)

    @property
    def state(self) -> str:
        return convert_to_snake_case(self.get("status"))

    @property
    def origination_date(self):
        return self.loan.get("origination_date")
        # return datetime.strptime(self.loan.origination_date, "%Y-%m-%d").date()

    @property
    def esign_date(self) -> date:
        return (
            datetime.strptime(self.get("cf237"), "%Y-%m-%d %H:%M:%S")
            .astimezone(timezone("US/Pacific"))
            .date()
        )

    @property
    def is_origination_date_equal_to_3_biz_days_after_esign_date(
        self,
    ) -> datetime.date:
        esign_datetime_pst = datetime.strptime(
            self.get("cf237"), "%Y-%m-%d %H:%M:%S"
        ).astimezone(timezone("US/Pacific"))
        origination_date_str = str(self.origination_date)
        if (
            date_expressions.next_business_days(3, esign_datetime_pst.date())
            == origination_date_str
        ):
            return True

        # check for the 11:00PM cutoff time from 4 business days ago
        if (
            date_expressions.next_business_days(4, esign_datetime_pst.date())
            == origination_date_str
            and esign_datetime_pst.hour == 23
        ):
            return True

        return f"Expected Origination Date {origination_date_str} to be equal Esign Date ({esign_datetime_pst}) + 3 business days"

    @property
    def first_payment_date(self):
        return self.get("first_payment_date")

    @property
    def final_payment_date(self):
        return self.get("final_payment_date")

    @property
    def partner_code(self) -> str:
        return self.get("partner").lower()

    @property
    def dti(self):
        return self.get("cf587")

    @property
    def ndi(self):
        return self.get("cf586")

    @property
    def appmossincederogpubrec(self):
        return self.get("cf588")

    @property
    def bureau_enquiry_date(self):
        return "TBD"

    @property
    def fico(self):
        return self.get("cf579")

    @property
    def investor_name(self):
        return "TBD"

    @property
    def address1(self):
        return self.get("address1")

    @property
    def address2(self):
        return self.get("address2")

    @property
    def address_city(self):
        return self.get("city")

    @property
    def address_state(self):
        state = self.get("state")
        if state.startswith("geo.state."):
            return state.split(".")[-1]
        return state

    @property
    def address_zipcode(self):
        return self.get("zipcode")

    @property
    def til_payments(self):
        """
        Parses the TIL payment schedule from the loan object.
        e.g. [{"count":59,"payment":"689.35","startDate":"07\/24\/2025"},{"count":1,"payment":"689.43","startDate":"06\/24\/2030"}]
        """
        try:
            return json.loads(self.get("til_payment_schedule"))
        except Exception as e:
            raise ValueError(
                f"Can't parse TIL payments {self.get('til_payment_schedule')}: {e}"
            )

    @property
    def til_most_occuring_payment(self) -> str:
        if not self.til_payments:
            raise ValueError("No TIL payments found for this loan.")
        sorted_payments = sorted(
            self.til_payments, key=lambda x: x["count"], reverse=True
        )
        return sorted_payments[0]["payment"]

    @property
    def credit_policy_version(self):
        return self.get("cf172")

    @property
    def pricing_tier(self):
        return f"t{self.get('cf570')}"

    @property
    def application_id(self):
        return self.get("cf130")  # cf659 is also the guid

    @property
    def requested_loan_amount(self):
        return float(self.get("cf131"))

    @property
    def premium_rate(self):
        return float(self.get("cf238"))

    @property
    def utm_source(self):
        return self.get("cf247")

    @property
    def utm_medium(self):
        return self.get("cf248")

    @property
    def utm_campaign(self):
        return self.get("cf664")

    @property
    def payoff_loan_id(self):
        # return HM<last group>
        return self.get("cf696")

    @property
    def ssn(self):
        return self.get("cf174")

    @property
    def borrower_full_name(self):
        return " ".join([self.get("first_name"), self.get("last_name")])

    @property
    def borrower_address(self):
        return f"{self.get('address1').strip()}, {self.get('city').strip()}, {self.get('state').strip()} {self.get('zipcode').strip()}"

    @property
    def loan_amount(self):
        # return a number, e.g. "10000.0"
        return float(self.get("loan_amount")) + float(self.get("underwriting"))

    @property
    def cf_loan_amount(self):
        # return a number, e.g. "10000.0"
        return float(self.get("cf668"))

    @property
    def loan_amount_as_money(self) -> str:
        # return a formatted string such as "32,000.00"
        return number_to_currency(Decimal(self.loan_amount))

    @property
    def loan_term(self) -> str:
        # return a number, e.g. "48"
        return str(int(self.get("loan_term")))

    @property
    def cf_loan_term(self) -> str:
        # return a number, e.g. "48"
        return self.get("cf672")

    @property
    def loan_apr(self) -> str:
        # return "13.02" for the raw value of Decimal("13.0183747")
        return str(round(self.get("apr"), 2))

    @property
    def origination_fee(self) -> float:
        # return 250.0
        return float(self.get("underwriting"))

    @property
    def cf_origination_fee(self) -> float:
        # return 250.0
        return float(self.get("cf669"))

    @property
    def origination_fee_as_percentage(self) -> float:
        return (self.origination_fee / self.loan_amount) * 100

    @property
    def pricing_model_type(self) -> str:
        return self.get("cf826")

    @property
    def interest_rate(self) -> float:
        return float(self.get("loan_rate"))

    @property
    def total_annual_income(self) -> float:
        return float(self.get("cf319"))

    @property
    def credit_policy_federal_tax_payment(self) -> float:
        return float(self.get("cf697"))

    @property
    def credit_policy_state_tax_payment(self) -> float:
        return float(self.get("cf698"))

    @property
    def monthly_housing_payment(self) -> float:
        return float(self.get("cf291"))

    @property
    def credit_policy_tradeline_nonmortgage_monthly_pay(self) -> float:
        return float(self.get("cf699"))

    @property
    def credit_policy_tradeline_revolving_balance(self) -> float:
        return float(self.get("cf700"))

    @property
    def credit_policy_tradeline_unsecured_installment_bala(self) -> float:
        return float(self.get("cf701"))

    @property
    def credit_policy_mo_since_oldest_trd_open(self) -> float:
        return float(self.get("cf702"))

    @property
    def credit_policy_satisfactory_open_trades(self) -> float:
        return float(self.get("cf704"))

    @property
    def credit_policy_trades_past_due_in_2_mo(self) -> float:
        return float(self.get("cf705"))

    @property
    def credit_policy_deduped_inq_6_mo(self) -> float:
        return float(self.get("cf706"))

    @property
    def credit_policy_trades_90_day_delinq_in_12_mo(self) -> float:
        return float(self.get("cf707"))

    @property
    def credit_policy_unsecured_installment_loans_opened(self) -> float:
        return float(self.get("cf708"))

    @property
    def credit_policy_days_since_unsecured_install_loan(self):
        return self.get("cf709")

    @property
    def credit_policy_days_since_unsecured_install_loan_in(self):
        return self.get("cf710")

    @property
    def credit_policy_max_util_of_install_loan(self) -> float:
        return float(self.get("cf711"))

    @property
    def credit_policy_percent_new_bc_trades_last_year(self) -> float:
        return float(self.get("cf712"))

    @property
    def credit_policy_requested_amount_to_revolving_ln_rt(self) -> float:
        return float(self.get("cf713"))

    @property
    def cm_6_score(self):
        return float(self.get("cf714"))

    @property
    def risk_model_score(self):
        return float(self.get("cf715"))

    @property
    def automation_identity_check_status(self) -> Optional[float]:
        return safe_to_float(self.get("cf940"))

    @property
    def automation_income_check_status(self) -> Optional[float]:
        return safe_to_float(self.get("cf941"))

    @property
    def automation_bank_account_check_status(self) -> Optional[float]:
        return safe_to_float(self.get("cf942"))

    @property
    def has_dynamic_verification(self) -> bool:
        """
        Check if a loan went through dynamic verification.
        Returns:
            bool: True if any status is not None and evaluates to True.
        """
        statuses = [
            self.automation_identity_check_status,
            self.automation_income_check_status,
            self.automation_bank_account_check_status,
        ]
        return any(status is not None and bool(status) for status in statuses)

    @property
    def total_stated_income(self) -> float:
        return safe_to_float(self.get("cf779"))

    ################################################
    # Portfolio attributes
    @property
    def has_classification_income_bypass(self) -> bool:
        """
            Check if the loan has a classification income bypass portfolio.
                - Classification: portfolio_id == 180
                - Income Bypass: portfolio_category_id == 34

        #     Returns:
        #         bool: True if the portfolio matches the classification income bypass criteria, False otherwise.
        #"""
        for portfolio in self.portfolios:
            if (
                portfolio["portfolio_id"] == 180
                and portfolio["portfolio_category_id"] == 34
            ):
                return True
        return False

    #################################################

    @property
    def purchase_amount(self) -> float:
        return safe_to_float(self.get("cf901"))

    @property
    def purchase_price(self) -> float:
        return safe_to_float(self.get("cf902"))

    @property
    def purchase_date(self) -> datetime.date:
        return datetime.strptime(self.get("cf900"), "%Y-%m-%d").date()

    @property
    def dcp_amount(self) -> float:
        """
        Calculate the total DCP amount by summing up the requested amounts for enabled DCPs.
        Returns:
            float: Sum of requested amounts for enabled DCPs.
        """
        fields = [
            ("cf497", "cf501"),
            ("cf504", "cf508"),
            ("cf628", "cf632"),
            ("cf635", "cf639"),
            ("cf642", "cf646"),
        ]
        return sum(
            (safe_to_float(self.get(amount)) if safe_to_float(self.get(enabled)) else 0)
            for enabled, amount in fields
        )

    @property
    def dcp_billers(self) -> int:
        """
        Calculate the total number of enabled DCP billers.
        Returns:
            int: Sum of dcp1_enabled to dcp5_enabled, treating None as 0.
        """
        fields = ["cf497", "cf504", "cf628", "cf635", "cf642"]
        return sum(1 if safe_to_float(self.get(field)) else 0 for field in fields)

    @property
    def swap_in_indicator(self) -> bool:
        return self.get("cf434")

    #############################################
    # Promissory Note attributes
    @property
    def promissory_note_loan_maturity_date(self) -> str:
        # return February 12, 2022
        return self.final_payment_date.strftime("%B %d, %Y")

    @property
    def promissory_note_first_payment_date(self) -> str:
        return self.first_payment_date.strftime("%B %d, %Y")

    @property
    def promissory_note_loan_origination_date(self) -> str:
        # return February 12, 2022
        return self.origination_date.strftime("%B %d, %Y")

    @property
    def promissory_note_loan_monthly_payment(self) -> str:
        # return 192.23
        return self.get("orig_final_payment_amount")  # custom_fields.cf674

    @property
    def promissory_note_interest_rate(self) -> str:
        # return "16.75"
        return self.get("cf676")

    @property
    def promissory_note_sign_date(self):
        # return 1/20/2022 # esign date
        # cf237: sample value 2024-11-05 22:38:03
        return datetime.strptime(self.get("cf237")).strftime("%-m/%-d/%Y")

    ################ Promissory Note

    #############################################
    # CRB attributes
    @property
    def crb_purchase_price(self) -> str:
        days = self.purchase_date - self.origination_date
        delta = days.days
        purchase_price = (
            0.965 + (((self.interest_rate / 100.0) - 0.01) / 365 * delta)
        ) * 100
        return str(round(purchase_price, 3))

    @property
    def crb_purchase_amount(self) -> str:
        purchase_amount = self.loan_amount * float(self.crb_purchase_price) / 100
        return str(round(purchase_amount, 3))

    ################ CRB attributes

    # @property
    # def document_urls(self):
    #     if self.attributes.get("document_urls"):
    #         return self.attributes.get("document_urls")

    #     document_urls = self.los_reader_client.get_loan_documents_for_delivery(
    #         self.partner_code, self.loan_id
    #     )
    #     self.normalize_cls_document_codes(document_urls)
    #     logging.info(f"Document URLs:\n{pretty(document_urls)}")
    #     self.attributes["document_urls"] = document_urls
    #     return document_urls

    # @property
    # def documents(self):
    #     if self.attributes.get("documents"):
    #         return self.attributes.get("documents")

    #     self.hints.append(self.documents_hint)

    #     cache_downloader = self.cache_downloader

    #     documents = {}
    #     for document_type, urls in self.document_urls.items():
    #         if len(urls) == 0:
    #             documents[document_type] = []
    #         elif len(urls) == 1:
    #             doc = LoanDocument(
    #                 url=urls[0],
    #                 document_type=document_type,
    #                 cache_path=self.cache_path,
    #                 cache_downloader=cache_downloader,
    #             )
    #             doc.document_type = document_type
    #             documents[document_type] = doc
    #         else:
    #             docs = []
    #             for url in urls:
    #                 doc = LoanDocument(
    #                     url=url,
    #                     document_type=document_type,
    #                     cache_path=self.cache_path,
    #                     cache_downloader=cache_downloader,
    #                 )
    #                 docs.append(doc)
    #             documents[document_type] = docs
    #     self.attributes["documents"] = dict2obj(documents)
    #     return self.attributes["documents"]

    # def normalize_cls_document_codes(self, document_urls: dict):
    #     # FTCU is promissory_note while the rest is
    #     # `authoritative_promissory_note`
    #     #
    #     # for consistency in the rules, we normalize
    #     # authoritative_promissory_note -> promissory_note
    #     if "authoritative_promissory_note" in document_urls:
    #         document_urls["promissory_note"] = document_urls.pop(
    #             "authoritative_promissory_note"
    #         )
    #     return document_urls

    # def documents_hint(self, rule_name: str) -> typing.Dict[str, str]:
    #     document_url = "{}api/apps/los_document_urls?loan_ids={}".format(
    #         self.airflow_base,
    #         self.loan_id,
    #     )

    #     document_type, rest = rule_name.split("::", 1)

    #     # if the document_type is in the document_urls dict
    #     if document_type in self.document_urls:
    #         return {
    #             f"{document_type}::document": dig(self.document_urls, document_type)
    #         }

    #     # handle missing document
    #     elif rest.startswith("document"):
    #         return {f"{document_type}::document": document_url}

    #     return {}
