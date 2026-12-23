"""Types shared by all bank alert readers."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from ferret.gmail.client import AlertEmail


@dataclass(frozen=True)
class AlertTx:
    account_kind: str  # 'card' or 'savings'
    bank: str  # display name, same as the statement parser's, e.g. "Emirates NBD"
    last4: str
    currency: str
    posted_on: date
    merchant: str
    amount_minor: int  # always >= 0; direction is is_credit
    is_credit: bool


class AlertReader(Protocol):
    bank: str
    gmail_query: str

    def matches(self, email: AlertEmail) -> bool: ...

    def read(self, email: AlertEmail) -> AlertTx | None:
        """None means the email is not a transaction alert."""
        ...
