"""HDFC Bank credit card alert emails: purchases and refunds."""

import re

from ferret.alerts.india import AMOUNT, IndiaCardReader

_CARD = r"HDFC Bank Credit Card ending (?P<last4>\d{4})"
_DAY = r"(?P<day>\d{1,2} [A-Z][a-z]{2}, \d{4})"
PURCHASE_RE = re.compile(
    rf"{AMOUNT} is debited from your {_CARD} towards (?P<merchant>.+?) on {_DAY}"
)
REFUND_RE = re.compile(
    rf"{AMOUNT} has been credited to your {_CARD} towards (?P<merchant>.+?) on {_DAY}"
)

READER = IndiaCardReader(
    bank="HDFC Bank",
    domains=("hdfcbank.net", "hdfcbank.com"),
    marker="HDFC Bank Credit Card ending",
    purchase=PURCHASE_RE,
    refund=REFUND_RE,
    day_format="%d %b, %Y",
)
