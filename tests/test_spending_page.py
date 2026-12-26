from datetime import date

from ferret import spending as sp
from ferret.web import spending_page as vm
from tests.test_spending import add_alert, add_card
from tests.test_statements_page import signed_in  # noqa: F401

TODAY = date(2026, 11, 14)


def seed(db, last4="4821", **kw):
    return add_card(db, last4, **kw)


def connect_gmail(db):
    db.execute(
        "INSERT INTO gmail_account (id, email, refresh_token_ciphertext, nonce, connected_at,"
        " status) VALUES (1, 'a@example.com', x'00', x'00', 1, 'connected')"
    )
    db.commit()


def test_resolve_month():
    assert vm.resolve_month("2026-09", ["2026-10"], TODAY) == "2026-09"
    assert vm.resolve_month("2026-13", ["2026-10"], TODAY) == "2026-10"
    assert vm.resolve_month("garbage", [], TODAY) == "2026-11"
    assert vm.resolve_month("2026-١٠", ["2026-10"], TODAY) == "2026-10"
    assert vm.resolve_month(None, ["2026-10"], TODAY) == "2026-10"


def test_parse_card():
    assert vm.parse_card("3") == 3
    assert vm.parse_card("") is None
    assert vm.parse_card("x") is None
    assert vm.parse_card("9" * 20) is None
    assert vm.parse_card("²") is None


def test_source_line():
    assert vm.source_line(sp.AlertSummary(3, "2026-10-28")) == (
        "From alert emails for 3 accounts · last alert 28 Oct 2026"
    )
    assert vm.source_line(sp.AlertSummary(1, "2026-10-05")) == (
        "From alert emails for 1 account · last alert 5 Oct 2026"
    )
    assert vm.source_line(sp.AlertSummary(0, None)) == "No alert emails yet"


def test_resolve_currency():
    assert vm.resolve_currency("INR", ["AED", "INR"]) == "INR"
    assert vm.resolve_currency("XYZ", ["AED", "INR"]) == "AED"
    assert vm.resolve_currency("", ["INR"]) == "INR"
    assert vm.resolve_currency("AED", []) is None


def test_resolve_card_other_currency_falls_back():
    options = [(1, "A")]
    assert vm.resolve_card("1", options) == 1
    assert vm.resolve_card("2", options) is None
    assert vm.resolve_card("x", options) is None


def test_also_lines_unknown_currency_noun(signed_in):  # noqa: F811
    usd = seed(signed_in, "5555", currency="USD")
    add_alert(signed_in, usd, "2026-10-10", "Shop", 100, "USD")
    aed = seed(signed_in)
    add_alert(signed_in, aed, "2026-10-10", "Noon", 100)
    (line,) = vm.also_lines(signed_in, "2026-10", "AED")
    assert (line["currency"], line["noun"]) == ("USD", "1 USD account")


def test_comparison_wording():
    def t(spent, prev, n=2):
        return sp.CurrencyTotal("AED", spent, prev, n)

    assert (
        vm.comparison(t(1500, 1000), "September") == "AED 5.00 more than September · 2 transactions"
    )
    assert (
        vm.comparison(t(1000, 1500), "September") == "AED 5.00 less than September · 2 transactions"
    )
    assert vm.comparison(t(1000, 1000), "September") == "Same as September · 2 transactions"
    assert vm.comparison(t(1000, None, 1), "September") == (
        "Nothing in September to compare · 1 transaction"
    )


def test_chart_geometry():
    months = ["2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"]
    series = [sp.MonthBar(m, v) for m, v in zip(months, [100, 0, -50, 1, 50, 25], strict=True)]
    bars = vm.chart("AED", series, "2026-10").bars
    assert (bars[0].height, bars[0].y) == (96, 0)
    assert bars[1].height == 0
    assert bars[2].height == 0
    assert bars[3].height == 2
    assert [b.current for b in bars] == [False] * 5 + [True]
    label = vm.chart("AED", series, "2026-10").aria_label
    assert label.startswith("Spending per month in AED: May 2026 AED 1.00")
    assert "October 2026 AED 0.25" in label


def test_merchant_widths():
    m = sp.MerchantTotal
    rows = vm.merchant_rows([m("A", "AED", 1000), m("B", "AED", 250), m("C", "INR", 40)])
    assert [r.width for r in rows["AED"]] == [100, 25]
    assert rows["INR"][0].width == 100


def test_first_run_page(client, signed_in):  # noqa: F811
    html = client.get("/").text
    assert "Let's find your spending" in html
    assert 'href="/gmail/connect"' in html and "Connect Gmail" in html
    assert "Read-only: it can't change or send anything." in html
    assert 'viewBox="0 0 48 48"' in html
    assert "Upload a statement" not in html and "Choose a PDF" not in html
    assert "/statements#upload" not in html
    assert "Supported now: Emirates NBD savings account and credit card" in html
    assert "turned on in your bank's app" in html
    assert "<select" not in html


def test_no_alerts_state(client, signed_in):  # noqa: F811
    connect_gmail(signed_in)
    html = client.get("/").text
    assert "No alert emails found yet" in html
    assert 'href="/statements"' in html
    assert "<table" not in html and "Let's find your spending" not in html


def test_stopped_gmail_without_alerts_shows_connect(client, signed_in):  # noqa: F811
    connect_gmail(signed_in)
    signed_in.execute("UPDATE gmail_account SET status = 'stopped'")
    signed_in.commit()
    html = client.get("/").text
    assert "Let's find your spending" in html and 'href="/gmail/connect"' in html
    assert "No alert emails found yet" not in html


def test_card_in_another_currency_than_its_alerts(client, signed_in):  # noqa: F811
    usd = seed(signed_in, "4444", currency="USD")
    add_alert(signed_in, usd, "2026-10-10", "Noon", 10000, "AED")
    signed_in.commit()
    assert [i for i, _ in vm.card_options(signed_in, "AED")] == [usd]
    assert vm.card_options(signed_in, "USD") == []
    html = client.get("/?currency=AED").text
    assert "AED 100.00" in html and "No transactions in" not in html


def test_main_page(client, signed_in):  # noqa: F811
    card = seed(signed_in)
    add_alert(signed_in, card, "2026-09-10", "Noon", 100000)
    add_alert(signed_in, card, "2026-10-10", "<b>Spinneys</b>", 150000)
    add_alert(signed_in, card, "2026-10-12", "Amazon refund", 19900, credit=1)
    signed_in.commit()
    html = client.get("/").text
    assert "Spent in October" in html
    assert "AED 1,301.00" in html
    assert "more than September" in html
    assert "From alert emails for 1 account · last alert 12 Oct 2026" in html
    assert 'chip chip-neutral">From alert emails, not verified' in html
    assert "Taken as your banks sent them" in html
    assert "By account" in html and "By card" not in html
    assert "Emirates NBD •• 4821" in html
    assert "Money coming in, like salary, isn&#39;t counted." in html or (
        "Money coming in, like salary, isn't counted." in html
    )
    body = html.split("<tbody>")[1]
    assert body.count("from alert email, not verified") == body.count("<tr>") == 2
    assert 'role="img"' in html and 'aria-label="Spending per month in AED' in html
    assert '<ol class="merchant-list">' in html
    assert 'chip chip-ok">Refund' in html
    assert 'amount-refund">-AED 199.00' in html
    assert "&lt;b&gt;Spinneys&lt;/b&gt;" in html and "<b>Spinneys" not in html
    assert "reconciled" not in html.lower() and "password" not in html.lower()
    assert "Account</th>" in html


def test_currency_switch_only_with_two_currencies(client, signed_in):  # noqa: F811
    aed = seed(signed_in)
    add_alert(signed_in, aed, "2026-10-10", "Noon", 10000)
    signed_in.commit()
    html = client.get("/").text
    assert "currency-switch" not in html and "All AED accounts" in html
    inr = seed(signed_in, "9034", currency="INR")
    add_alert(signed_in, inr, "2026-10-11", "Zomato", 50000, currency="INR")
    signed_in.commit()
    html = client.get("/").text
    assert html.count("aria-pressed") == 2
    assert 'aria-pressed="true">AED' in html and 'aria-pressed="false">INR' in html
    assert 'type="submit" class="currency-option" name="currency" value="INR"' in html
    assert (
        '<form class="currency-switch" method="get"' in html
        and '<a class="currency-option' not in html
    )
    html = client.get("/?currency=INR").text
    assert "INR 500.00" in html and "AED 100.00" not in html.split("Also")[0]
    assert "All INR accounts" in html and "Emirates NBD •• 4821" not in html
    assert 'aria-pressed="true">INR' in html
    other = client.get(f"/?currency=AED&card={inr}").text
    assert "Noon" in other and "Zomato" not in other


def test_currencies_never_added(client, signed_in):  # noqa: F811
    aed = seed(signed_in)
    inr = seed(signed_in, "9034", currency="INR")
    add_alert(signed_in, aed, "2026-10-10", "Noon", 10000)
    add_alert(signed_in, inr, "2026-10-11", "Zomato", 50000, currency="INR")
    signed_in.commit()
    html = client.get("/").text
    assert html.count('class="total-amount') == 1
    assert "AED 100.00" in html
    assert "currency=INR" in html and "INR 500.00" in html and "on 1 India card." in html
    assert "600.00" not in html


def test_no_transactions_month(client, signed_in):  # noqa: F811
    card = seed(signed_in)
    add_alert(signed_in, card, "2026-10-10", "Noon", 10000)
    signed_in.commit()
    html = client.get("/?month=2026-11").text
    assert "No transactions in November yet." in html
    assert "<table" not in html


def test_filters(client, signed_in):  # noqa: F811
    a, b = seed(signed_in), seed(signed_in, "9034")
    add_alert(signed_in, a, "2026-10-10", "Noon", 10000)
    add_alert(signed_in, b, "2026-10-11", "Zomato", 20000)
    signed_in.commit()
    html = client.get(f"/?card={b}").text
    assert "Zomato" in html and "Noon" not in html
    assert f'value="{b}" selected' in html
    assert 'value="2026-10" selected' in html
    bad = client.get("/?month=bad&card=x&currency=zz")
    assert bad.status_code == 200
    assert 'value="2026-10" selected' in bad.text
    assert client.get("/?month=2026-13").status_code == 200
    assert client.get("/?month=0001-01&card=%C2%B2").status_code == 200
    assert "Noon" in client.get("/?card=424242").text


def test_first_50_rows(client, signed_in):  # noqa: F811
    card = seed(signed_in)
    for i in range(55):
        add_alert(signed_in, card, f"2026-10-{i % 28 + 1:02d}", f"Shop {i}", 100)
    signed_in.commit()
    body = client.get("/").text.split("<tbody>")[1]
    assert body.count("<tr>") == 50


def seed_october(db, n, name="Shop {}"):
    card = seed(db)
    for i in range(n):
        add_alert(db, card, f"2026-10-{i % 28 + 1:02d}", name.format(i), 100 + i)
    db.commit()
    return card


def test_parse_offset():
    assert vm.parse_offset("50") == 50
    for bad in ("", "x", "-5", "9" * 20, "²"):
        assert vm.parse_offset(bad) == 0


def test_tx_page_more_flag(signed_in):  # noqa: F811
    seed_october(signed_in, 51)
    page = vm.tx_page(signed_in, "2026-10", "AED", None, "", 0)
    assert page["more"] and len(page["rows"]) == 50 and page["next_offset"] == 50
    assert not vm.tx_page(signed_in, "2026-10", "AED", None, "", 1)["more"]


def test_show_more_appends_and_disappears(client, signed_in):  # noqa: F811
    seed_october(signed_in, 120)
    body = client.get("/").text.split("<tbody>")[1]
    assert body.count("<tr>") == 50 and "offset=50" in body and "currency=AED" in body
    second = client.get("/transactions/rows?month=2026-10&offset=50").text
    assert second.count("<tr>") == 50
    assert 'class="tx-more-row"' in second and "offset=100" in second
    last = client.get("/transactions/rows?month=2026-10&offset=100").text
    assert last.count("<tr>") == 20 and "Show more" not in last


def test_exactly_50_rows_no_show_more(client, signed_in):  # noqa: F811
    seed_october(signed_in, 50)
    assert "Show more" not in client.get("/").text


def test_search_by_merchant_and_amount(client, signed_in):  # noqa: F811
    card = seed(signed_in)
    add_alert(signed_in, card, "2026-10-10", "Noon", 41275)
    add_alert(signed_in, card, "2026-10-11", "Spinneys", 5000)
    signed_in.commit()
    html = client.get("/transactions?month=2026-10&q=noon").text
    assert "Noon" in html and "Spinneys" not in html
    html = client.get("/transactions?month=2026-10&q=412.75").text
    assert "Noon" in html and "Spinneys" not in html
    full = client.get("/?month=2026-10&q=noon").text
    assert 'value="noon"' in full and "Spinneys" not in full.split("<tbody>")[1]


def test_search_no_results(client, signed_in):  # noqa: F811
    seed_october(signed_in, 3)
    html = client.get("/transactions?month=2026-10&q=xyz").text
    assert 'No transactions match "xyz" in October.' in html
    assert "<table" not in html
    assert client.get("/transactions?month=2026-10").text.strip() != ""


def test_search_escapes_query(client, signed_in):  # noqa: F811
    seed_october(signed_in, 3)
    html = client.get("/transactions", params={"month": "2026-10", "q": "<b>x"}).text
    assert "&lt;b&gt;x" in html and "<b>x" not in html


def test_search_keeps_query_in_show_more(client, signed_in):  # noqa: F811
    seed_october(signed_in, 60)
    assert "q=shop" in client.get("/transactions?month=2026-10&q=shop").text


def test_page_has_search_and_skeleton(client, signed_in):  # noqa: F811
    seed_october(signed_in, 3)
    html = client.get("/").text
    assert 'placeholder="Search merchant or amount"' in html
    assert 'role="search"' in html and 'class="tx-skeleton"' in html
    assert "spinner" not in html


def test_partials_require_sign_in(client):
    assert client.get("/transactions").status_code == 303
    assert client.get("/transactions/rows").status_code == 303


def test_partials_signed_out_htmx_gets_hx_redirect(client):
    for path in ("/transactions", "/transactions/rows"):
        r = client.get(path, headers={"HX-Request": "true"})
        assert r.status_code == 204
        assert r.headers["HX-Redirect"] == "/signin"
