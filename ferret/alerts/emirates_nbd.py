"""Emirates NBD credit card alert emails: purchases and refunds."""

import re
from datetime import datetime
from decimal import Decimal
from email.utils import parseaddr

from ferret.alerts.base import AlertTx
from ferret.gmail.client import AlertEmail
from ferret.money import MINOR_UNITS, to_minor

BANK = "Emirates NBD"  # same as ferret.parsers.emirates_nbd.BANK so statement cards are reused
GMAIL_QUERY = "from:emiratesnbd.com -has:attachment"
_DOMAIN = "emiratesnbd.com"
AMOUNT = r"(?P<currency>[A-Z]{3}) (?P<amount>\d{1,3}(?:,\d{3})*\.\d{2})"
DAY = r"(?P<day>\d{2}-[A-Z][a-z]{2}-\d{4})"
PURCHASE_RE = re.compile(
    rf"Purchase of {AMOUNT} with your Credit Card ending (?P<last4>\d{{4}})"
    rf" at (?P<merchant>.+?) on {DAY}"
)
REFUND_RE = re.compile(
    rf"A refund of {AMOUNT} from (?P<merchant>.+?) has been credited to your Credit Card ending"
    rf" (?P<last4>\d{{4}}) on {DAY}"
)


def from_enbd(sender: str) -> bool:
    domain = parseaddr(sender)[1].lower().rpartition("@")[2]
    return domain == _DOMAIN or domain.endswith("." + _DOMAIN)


class EmiratesNbdCardReader:
    bank = BANK
    gmail_query = GMAIL_QUERY

    def matches(self, email: AlertEmail) -> bool:
        return from_enbd(email.sender) and "Credit Card ending" in email.text

    def read(self, email: AlertEmail) -> AlertTx | None:
        is_credit = False
        found = PURCHASE_RE.search(email.text)
        if found is None:
            is_credit = True
            found = REFUND_RE.search(email.text)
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
            account_kind="card",
            bank=BANK,
            last4=found["last4"],
            currency=currency,
            posted_on=posted_on,
            merchant=merchant,
            amount_minor=amount_minor,
            is_credit=is_credit,
        )


READER = EmiratesNbdCardReader()
