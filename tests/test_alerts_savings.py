from datetime import date

from ferret.alerts import AlertTx, read_alert, store_alert
from ferret.alerts.emirates_nbd import READER as CARD_READER
from ferret.alerts.emirates_nbd_savings import READER
from tests.fixtures.alerts import (
    ENBD_SALARY,
    ENBD_TRANSFER_IN,
    enbd_bill_payment,
    enbd_debit_card,
    enbd_email,
    enbd_purchase,
    enbd_transfer_out,
)


def test_debit_card_read():
    assert READER.read(enbd_debit_card()) == AlertTx(
        "savings",
        "Emirates NBD",
        "3307",
        "AED",
        date(2026, 10, 12),
        "Green Leaf Market, Dubai",
        12000,
        False,
    )


def test_bill_payment_read():
    result = READER.read(enbd_bill_payment())
    assert result == AlertTx(
        "savings",
        "Emirates NBD",
        "3307",
        "AED",
        date(2026, 10, 13),
        "Dubai Water Utility",
        31075,
        False,
    )


def test_transfer_out_read():
    result = READER.read(enbd_transfer_out())
    assert (result.merchant, result.amount_minor, result.posted_on, result.last4) == (
        "Jordan Lee",
        150000,
        date(2026, 10, 15),
        "3307",
    )


def test_salary_and_transfer_in_not_read():
    for email in (ENBD_SALARY, ENBD_TRANSFER_IN):
        assert READER.matches(email) is True
        assert READER.read(email) is None
        assert read_alert(email) is None


def test_card_and_savings_readers_do_not_overlap():
    assert not READER.matches(enbd_purchase())
    assert not CARD_READER.matches(enbd_debit_card())
    assert read_alert(enbd_debit_card()).account_kind == "savings"
    assert read_alert(enbd_purchase()).account_kind == "card"


def test_other_sender_not_matched():
    email = enbd_email(enbd_debit_card().text, sender="someone@example.com")
    assert not READER.matches(email)


def test_bad_date_currency_or_payee_is_none():
    assert READER.read(enbd_debit_card(day="31-Feb-2026")) is None
    assert READER.read(enbd_transfer_out(payee=",")) is None
    text = enbd_bill_payment().text.replace("AED", "XYZ")
    assert READER.read(enbd_email(text)) is None


def test_payee_with_on():
    assert READER.read(enbd_transfer_out(payee="Shop on Main")).merchant == "Shop on Main"


def test_savings_alerts_store_on_one_savings_row(user):
    emails = [enbd_debit_card(), enbd_bill_payment(), enbd_transfer_out()]
    for i, email in enumerate(emails, 1):
        assert store_alert(user.db, f"s{i}", read_alert(email)) is True
        count = user.db.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
        assert count == 1
    cards = user.db.execute("SELECT bank, last4, currency, kind FROM cards").fetchall()
    assert [tuple(c) for c in cards] == [("Emirates NBD", "3307", "AED", "savings")]
    rows = user.db.execute(
        "SELECT merchant, amount_minor, is_credit, source FROM transactions ORDER BY id"
    ).fetchall()
    assert [tuple(r) for r in rows] == [
        ("Green Leaf Market, Dubai", 12000, 0, "alert"),
        ("Dubai Water Utility", 31075, 0, "alert"),
        ("Jordan Lee", 150000, 0, "alert"),
    ]


def test_incoming_stores_nothing(user):
    for i, email in enumerate((ENBD_SALARY, ENBD_TRANSFER_IN)):
        tx = read_alert(email)
        if tx is not None:
            store_alert(user.db, f"i{i}", tx)
    assert user.db.execute("SELECT COUNT(*) FROM cards").fetchone()[0] == 0
    assert user.db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0


def test_savings_and_card_with_same_last4_stay_separate(user):
    card = enbd_purchase(last4="3307")
    assert store_alert(user.db, "c1", read_alert(card)) is True
    assert store_alert(user.db, "s1", read_alert(enbd_debit_card())) is True
    rows = user.db.execute(
        "SELECT c.kind, COUNT(*) FROM transactions t JOIN cards c ON c.id = t.card_id"
        " GROUP BY c.kind ORDER BY c.kind"
    ).fetchall()
    assert [tuple(r) for r in rows] == [("card", 1), ("savings", 1)]
    assert user.db.execute("SELECT COUNT(*) FROM cards").fetchone()[0] == 2
