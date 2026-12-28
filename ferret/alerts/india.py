"""Shared reader for India credit card alert emails: purchases and refunds, always INR."""

import re
from datetime import datetime
from decimal import Decimal
from email.utils import parseaddr

from ferret.alerts.base import AlertTx
from ferret.gmail.client import AlertEmail
from ferret.money import to_minor

CURRENCY = "INR"
# "Rs.245.50", "Rs 1,245.00", "INR 1,23,456.00": Indian digit grouping is accepted.
AMOUNT = r"(?:Rs\.?|INR)\s?(?P<amount>\d[\d,]*(?:\.\d{1,2})?)"


def from_domain(sender: str, domains: tuple[str, ...]) -> bool:
    domain = parseaddr(sender)[1].lower().rpartition("@")[2]
    return any(domain == d or domain.endswith("." + d) for d in domains)


class IndiaCardReader:
    """Each bank supplies its sender domains, patterns and date format; the rest is shared.

    Patterns capture `amount`, `last4`, `merchant` and `day`.
    """

    def __init__(
        self,
        *,
        bank: str,
        domains: tuple[str, ...],
        marker: str,
        purchase: re.Pattern[str],
        refund: re.Pattern[str],
        day_format: str,
    ):
        self.bank = bank
        self.domains = domains
        self.gmail_query = "(" + " OR ".join(f"from:{d}" for d in domains) + ") -has:attachment"
        self._marker = marker
        self._purchase = purchase
        self._refund = refund
        self._day_format = day_format

    def matches(self, email: AlertEmail) -> bool:
        return from_domain(email.sender, self.domains) and self._marker in email.text

    def read(self, email: AlertEmail) -> AlertTx | None:
        is_credit = False
        found = self._purchase.search(email.text)
        if found is None:
            is_credit = True
            found = self._refund.search(email.text)
        if found is None:
            return None
        try:
            posted_on = datetime.strptime(found["day"], self._day_format).date()
            amount_minor = to_minor(Decimal(found["amount"].replace(",", "")), CURRENCY)
        except ValueError:
            return None
        merchant = found["merchant"].strip().rstrip(".,").strip()
        if not merchant:
            return None
        return AlertTx(
            account_kind="card",
            bank=self.bank,
            last4=found["last4"],
            currency=CURRENCY,
            posted_on=posted_on,
            merchant=merchant,
            amount_minor=amount_minor,
            is_credit=is_credit,
        )
