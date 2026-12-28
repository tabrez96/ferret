from datetime import date

import pytest

from ferret.alerts import ALERT_READERS, read_alert, store_alert
from ferret.alerts.hdfc import READER as HDFC
from ferret.alerts.icici import READER as ICICI
from ferret.alerts.india import from_domain
from ferret.alerts.sbi_card import READER as SBI
from tests.fixtures.alerts import (
    HDFC_NOISE,
    ICICI_NOISE,
    SBI_NOISE,
    enbd_purchase,
    hdfc_purchase,
    hdfc_refund,
    icici_purchase,
    icici_refund,
    india_email,
    sbi_purchase,
    sbi_refund,
)

BANKS = [
    (
        "HDFC Bank",
        HDFC,
        hdfc_purchase,
        hdfc_refund,
        "Palm Grove Cafe",
        "Harbor Books",
        HDFC_NOISE,
        24550,
    ),
    (
        "ICICI Bank",
        ICICI,
        icici_purchase,
        icici_refund,
        "PALM GROVE CAFE",
        "HARBOR BOOKS",
        ICICI_NOISE,
        124500,
    ),
    (
        "SBI Card",
        SBI,
        sbi_purchase,
        sbi_refund,
        "Palm Grove Cafe",
        "Harbor Books",
        SBI_NOISE,
        24550,
    ),
]
IDS = [b[0] for b in BANKS]


@pytest.mark.parametrize(
    ("bank", "reader", "purchase", "refund", "m1", "m2", "noise", "amount"), BANKS, ids=IDS
)
def test_purchase_and_refund_become_inr_transactions(
    bank, reader, purchase, refund, m1, m2, noise, amount
):
    bought = read_alert(purchase(), ALERT_READERS)
    assert (bought.bank, bought.account_kind, bought.last4, bought.currency) == (
        bank,
        "card",
        "4821",
        "INR",
    )
    assert (bought.posted_on, bought.merchant, bought.is_credit) == (date(2026, 10, 14), m1, False)
    assert bought.amount_minor == amount
    returned = read_alert(refund(), ALERT_READERS)
    assert (returned.posted_on, returned.merchant, returned.amount_minor, returned.is_credit) == (
        date(2026, 10, 16),
        m2,
        8900,
        True,
    )


@pytest.mark.parametrize(
    ("bank", "reader", "purchase", "refund", "m1", "m2", "noise", "amount"), BANKS, ids=IDS
)
def test_non_transaction_emails_store_nothing(
    user, bank, reader, purchase, refund, m1, m2, noise, amount
):
    db = user.db
    for email in noise:
        assert reader.matches(email)
        assert reader.read(email) is None
        assert read_alert(email) is None
    assert db.execute("SELECT COUNT(*) FROM cards").fetchone()[0] == 0
    assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0


@pytest.mark.parametrize(
    ("bank", "reader", "purchase", "refund", "m1", "m2", "noise", "amount"), BANKS, ids=IDS
)
def test_two_cards_become_two_accounts(user, bank, reader, purchase, refund, m1, m2, noise, amount):
    db = user.db
    for n, last4 in enumerate(("4821", "7730", "4821")):
        store_alert(db, f"m{n}", read_alert(purchase(last4=last4), ALERT_READERS))
    cards = db.execute("SELECT bank, last4, currency, kind FROM cards ORDER BY last4").fetchall()
    assert [tuple(c) for c in cards] == [
        (bank, "4821", "INR", "card"),
        (bank, "7730", "INR", "card"),
    ]
    assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 3


@pytest.mark.parametrize(
    ("bank", "reader", "purchase", "refund", "m1", "m2", "noise", "amount"), BANKS, ids=IDS
)
def test_other_sender_and_other_bank_not_matched(
    bank, reader, purchase, refund, m1, m2, noise, amount
):
    spoofed = india_email("Alerts <alerts@evil.example>", purchase().text)
    assert not reader.matches(spoofed)
    assert read_alert(spoofed) is None
    assert not reader.matches(enbd_purchase())
    assert reader.read(india_email(purchase().sender, "Rs.10.00 spent somewhere on a card")) is None


def test_indian_grouping_and_whole_rupees():
    big = HDFC.read(hdfc_purchase(amount="1,23,456.00"))
    assert big.amount_minor == 12345600
    assert HDFC.read(hdfc_purchase(amount="500")).amount_minor == 50000


def test_bad_date_and_empty_merchant_skipped():
    assert HDFC.read(hdfc_purchase(day="32 Oct, 2026")) is None
    assert ICICI.read(icici_purchase(merchant="")) is None


def test_gmail_queries_and_domains():
    assert HDFC.gmail_query == "(from:hdfcbank.net OR from:hdfcbank.com) -has:attachment"
    assert ICICI.gmail_query == "(from:icicibank.com) -has:attachment"
    assert from_domain("x <a@mail.sbicard.com>", ("sbicard.com",))
    assert not from_domain("x <a@notsbicard.com>", ("sbicard.com",))


def test_icici_keeps_periods_in_merchant_names():
    for merchant in ("AMAZON.IN", "WWW.SHOP.CO.IN"):
        assert ICICI.read(icici_purchase(merchant=merchant)).merchant == merchant
        assert ICICI.read(icici_refund(merchant=merchant)).merchant == merchant


def test_sbi_date_inside_merchant_is_not_the_date():
    merchant = "Cafe on 01/01/26 Road"
    bought = SBI.read(sbi_purchase(merchant=merchant))
    assert (bought.merchant, bought.posted_on) == (merchant, date(2026, 10, 14))
    returned = SBI.read(sbi_refund(merchant=merchant))
    assert (returned.merchant, returned.posted_on) == (merchant, date(2026, 10, 16))


def test_sbi_four_digit_year_is_not_read_as_two_digit():
    assert SBI.read(sbi_purchase(day="14/10/2026")) is None
    assert SBI.read(sbi_refund(day="16/10/2026")) is None
    assert SBI.read(sbi_purchase(day="14/10/26")).posted_on == date(2026, 10, 14)
