"""Search Gmail for bank alert emails and store their transactions."""

import logging
from collections.abc import Sequence

from ferret.alerts import ALERT_READERS, AlertReader, read_alert, store_alert
from ferret.gmail.client import GmailFactory, GmailRevoked
from ferret.keys import FIELD_GMAIL_REFRESH_TOKEN, decrypt_field

logger = logging.getLogger(__name__)

POLL_INTERVAL_SECONDS = 6 * 60 * 60
FIRST_LOOKBACK_SECONDS = 90 * 24 * 60 * 60  # first check after connecting
OVERLAP_SECONDS = 24 * 60 * 60  # late-indexed mail; gmail_seen removes repeats


def gmail_connected(user_db) -> bool:
    row = user_db.execute("SELECT status FROM gmail_account WHERE id = 1").fetchone()
    return row is not None and row["status"] == "connected"


def search_since(row) -> int:
    if row["last_checked_at"] is None:
        return row["connected_at"] - FIRST_LOOKBACK_SECONDS
    return row["last_checked_at"] - OVERLAP_SECONDS


def poll_gmail(
    user_db,
    dek: bytes,
    *,
    gmail_factory: GmailFactory,
    now: int,
    readers: Sequence[AlertReader] = ALERT_READERS,
) -> int:
    """Read new alert emails from Gmail. Returns the number of transactions stored."""
    row = user_db.execute("SELECT * FROM gmail_account WHERE id = 1").fetchone()
    if row is None or row["status"] != "connected":
        return 0
    token = decrypt_field(
        dek, row["refresh_token_ciphertext"], row["nonce"], field=FIELD_GMAIL_REFRESH_TOKEN
    )
    api = gmail_factory(token)
    since = search_since(row)
    stored = 0
    try:
        for query in dict.fromkeys(r.gmail_query for r in readers):
            for message_id in api.search(f"{query} after:{since}"):
                seen = user_db.execute(
                    "SELECT 1 FROM gmail_seen WHERE message_id = ?", (message_id,)
                ).fetchone()
                if seen:
                    continue
                tx = read_alert(api.message_text(message_id), readers)
                if tx is not None and store_alert(user_db, message_id, tx):
                    stored += 1
                # Store first, mark seen after: a crash in between refetches the message and the
                # gmail_message_id dedupe drops the copy.
                with user_db:
                    user_db.execute(
                        "INSERT INTO gmail_seen (message_id, seen_at) VALUES (?, ?)",
                        (message_id, now),
                    )
    except GmailRevoked:
        with user_db:
            user_db.execute("UPDATE gmail_account SET status = 'stopped' WHERE id = 1")
        logger.info("gmail: access revoked, stopped")
        return stored
    with user_db:
        user_db.execute("UPDATE gmail_account SET last_checked_at = ? WHERE id = 1", (now,))
    logger.info("gmail: %d alert transactions stored", stored)
    return stored
