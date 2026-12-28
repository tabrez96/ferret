"""Bank alert emails: readers that turn them into transactions, and the store that saves them."""

from collections.abc import Sequence

from ferret.alerts.base import AlertReader, AlertTx
from ferret.alerts.emirates_nbd import READER as EMIRATES_NBD_CARD
from ferret.alerts.emirates_nbd_savings import READER as EMIRATES_NBD_SAVINGS
from ferret.alerts.hdfc import READER as HDFC
from ferret.alerts.icici import READER as ICICI
from ferret.alerts.sbi_card import READER as SBI_CARD
from ferret.gmail.client import AlertEmail

ALERT_READERS: tuple[AlertReader, ...] = (
    EMIRATES_NBD_CARD,
    EMIRATES_NBD_SAVINGS,
    HDFC,
    ICICI,
    SBI_CARD,
)

__all__ = ["ALERT_READERS", "AlertReader", "AlertTx", "read_alert", "store_alert"]


def read_alert(email: AlertEmail, readers: Sequence[AlertReader] = ALERT_READERS) -> AlertTx | None:
    for reader in readers:
        if reader.matches(email):
            tx = reader.read(email)
            if tx is not None:
                return tx
    return None


def store_alert(user_db, message_id: str, tx: AlertTx) -> bool:
    """Save one alert transaction, creating its card or account. False if already stored."""
    with user_db:
        user_db.execute(
            "INSERT INTO cards (bank, last4, currency, kind) VALUES (?, ?, ?, ?)"
            " ON CONFLICT (bank, last4, kind) DO NOTHING",
            (tx.bank, tx.last4, tx.currency, tx.account_kind),
        )
        card_id = user_db.execute(
            "SELECT id FROM cards WHERE bank = ? AND last4 = ? AND kind = ?",
            (tx.bank, tx.last4, tx.account_kind),
        ).fetchone()[0]
        cursor = user_db.execute(
            "INSERT INTO transactions (card_id, posted_on, merchant, amount_minor, currency,"
            " is_credit, source, gmail_message_id) VALUES (?, ?, ?, ?, ?, ?, 'alert', ?)"
            " ON CONFLICT (gmail_message_id) DO NOTHING",
            (
                card_id,
                tx.posted_on.isoformat(),
                tx.merchant,
                tx.amount_minor,
                tx.currency,
                int(tx.is_credit),
                message_id,
            ),
        )
        return cursor.rowcount == 1
