"""Emirates NBD savings account alert emails: money going out. Money coming in is skipped."""

import re
from datetime import datetime
from decimal import Decimal

from ferret.alerts.base import AlertTx
from ferret.alerts.emirates_nbd import AMOUNT, BANK, DAY, GMAIL_QUERY, from_enbd
from ferret.gmail.client import AlertEmail
from ferret.money import MINOR_UNITS, to_minor

_ACCOUNT = r"Account ending (?P<last4>\d{4})"
DEBIT_CARD_RE = re.compile(
    rf"Purchase of {AMOUNT} with your Debit Card ending \d{{4}} linked to {_ACCOUNT}"
    rf" at (?P<merchant>.+?) on {DAY}"
)
BILL_PAYMENT_RE = re.compile(
    rf"Bill payment of {AMOUNT} to (?P<merchant>.+?) from your {_ACCOUNT} on {DAY}"
)
TRANSFER_OUT_RE = re.compile(
    rf"{AMOUNT} has been transferred from your {_ACCOUNT} to (?P<merchant>.+?) on {DAY}"
)
# Money coming in (salary, transfers in) matches none of these and is never stored.
OUTGOING = (DEBIT_CARD_RE, BILL_PAYMENT_RE, TRANSFER_OUT_RE)


class EmiratesNbdSavingsReader:
    bank = BANK
    gmail_query = GMAIL_QUERY

    def matches(self, email: AlertEmail) -> bool:
        return from_enbd(email.sender) and "Account ending" in email.text

    def read(self, email: AlertEmail) -> AlertTx | None:
        found = next((m for r in OUTGOING if (m := r.search(email.text))), None)
        if found is None:
            return None
        currency = found["currency"]
        if currency not in MINOR_UNITS:
            return None
        try:
            posted_on = datetime.strptime(found["day"], "%d-%b-%Y").date()
        except ValueError:
            return None
        merchant = found["merchant"].strip().rstrip(",").strip()
        if not merchant:
            return None
        amount_minor = to_minor(Decimal(found["amount"].replace(",", "")), currency)
        return AlertTx(
            account_kind="savings",
            bank=BANK,
            last4=found["last4"],
            currency=currency,
            posted_on=posted_on,
            merchant=merchant,
            amount_minor=amount_minor,
            is_credit=False,
        )


READER = EmiratesNbdSavingsReader()
