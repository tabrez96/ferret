from datetime import date

from ferret.alerts import AlertTx, read_alert, store_alert
from ferret.alerts.emirates_nbd import READER
from tests.fixtures.alerts import (
    ENBD_MARKETING,
    ENBD_OTP,
    enbd_email,
    enbd_purchase,
    enbd_refund,
)


def tx(**kw):
    base = dict(
        account_kind="card",
        bank="Emirates NBD",
        last4="4821",
        currency="AED",
        posted_on=date(2026, 10, 14),
        merchant="Palm Grove Cafe",
        amount_minor=24550,
        is_credit=False,
    )
    return AlertTx(**{**base, **kw})


def test_enbd_purchase_read():
    assert READER.read(enbd_purchase()) == AlertTx(
        "card",
        "Emirates NBD",
        "4821",
        "AED",
        date(2026, 10, 14),
        "Palm Grove Cafe, Dubai",
        24550,
        False,
    )


def test_enbd_refund_is_credit():
    result = READER.read(enbd_refund())
    assert result.is_credit is True
    assert (result.amount_minor, result.merchant) == (8900, "Harbor Books")
    assert result.posted_on == date(2026, 10, 16)


def test_enbd_thousands_and_merchant_with_on():
    result = READER.read(enbd_purchase(merchant="Shop on Main", amount="1,245.00"))
    assert (result.amount_minor, result.merchant) == (124500, "Shop on Main")


def test_enbd_otp_and_marketing_not_transactions():
    assert READER.matches(ENBD_OTP)
    for email in (ENBD_OTP, ENBD_MARKETING):
        assert READER.read(email) is None
        assert read_alert(email, [READER]) is None


def test_enbd_other_sender_not_matched():
    for sender in ("alerts@emiratesnbd.com.evil.test", "someone@example.com", "no-address"):
        assert not READER.matches(enbd_email(enbd_purchase().text, sender=sender))
    assert READER.matches(enbd_email(enbd_purchase().text, sender="a@mail.emiratesnbd.com"))


def test_enbd_bad_date_or_currency_is_none():
    assert READER.read(enbd_purchase(day="31-Feb-2026")) is None
    assert READER.read(enbd_purchase(currency="XYZ")) is None
    assert READER.read(enbd_purchase(merchant=",")) is None


def test_read_alert_returns_purchase():
    assert read_alert(enbd_purchase(), [READER]).last4 == "4821"


def test_store_alert_creates_card_once(user):
    assert store_alert(user.db, "m1", tx()) is True
    assert store_alert(user.db, "m2", tx(is_credit=True)) is True
    cards = user.db.execute("SELECT bank, last4, currency, kind FROM cards").fetchall()
    assert [tuple(c) for c in cards] == [("Emirates NBD", "4821", "AED", "card")]
    rows = user.db.execute("SELECT source, statement_id FROM transactions").fetchall()
    assert [tuple(r) for r in rows] == [("alert", None)] * 2


def test_store_alert_reuses_statement_card(user):
    user.db.execute(
        "INSERT INTO cards (id, bank, last4, currency) VALUES (7, 'Emirates NBD', '4821', 'USD')"
    )
    store_alert(user.db, "m1", tx())
    assert user.db.execute("SELECT COUNT(*) FROM cards").fetchone()[0] == 1
    assert user.db.execute("SELECT card_id FROM transactions").fetchone()[0] == 7


def test_store_alert_same_message_twice(user):
    assert store_alert(user.db, "m1", tx()) is True
    assert store_alert(user.db, "m1", tx()) is False
    assert user.db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 1
