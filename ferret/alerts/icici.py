"""ICICI Bank credit card alert emails: purchases and refunds."""

import re

from ferret.alerts.india import AMOUNT, IndiaCardReader

_CARD = r"Your ICICI Bank Credit Card XX(?P<last4>\d{4})"
_DAY = r"(?P<day>[A-Z][a-z]{2} \d{1,2}, \d{4})"
_INFO = r"Info: (?P<merchant>[^\s.].*?)\.(?=\s|$)"
PURCHASE_RE = re.compile(
    rf"{_CARD} has been used for a transaction of {AMOUNT} on {_DAY} at [\d:]+ [AP]M\. {_INFO}"
)
REFUND_RE = re.compile(rf"{_CARD} has been credited with {AMOUNT} on {_DAY}\. {_INFO}")

READER = IndiaCardReader(
    bank="ICICI Bank",
    domains=("icicibank.com",),
    marker="ICICI Bank Credit Card XX",
    purchase=PURCHASE_RE,
    refund=REFUND_RE,
    day_format="%b %d, %Y",
)
