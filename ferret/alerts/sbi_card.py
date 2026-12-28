"""SBI Card credit card alert emails: purchases and refunds."""

import re

from ferret.alerts.india import AMOUNT, IndiaCardReader

_CARD = r"SBI Credit Card ending (?P<last4>\d{4})"
_DAY = r"(?P<day>\d{2}/\d{2}/\d{2})(?!\d)"
PURCHASE_RE = re.compile(rf"{AMOUNT} spent on your {_CARD} at (?P<merchant>.+?) on {_DAY}\.")
REFUND_RE = re.compile(rf"{AMOUNT} refunded to your {_CARD} by (?P<merchant>.+?) on {_DAY}\.")

READER = IndiaCardReader(
    bank="SBI Card",
    domains=("sbicard.com",),
    marker="SBI Credit Card ending",
    purchase=PURCHASE_RE,
    refund=REFUND_RE,
    day_format="%d/%m/%y",
)
