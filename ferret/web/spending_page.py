"""View model for S02: turns ferret.spending figures into what spending.html renders."""

from dataclasses import dataclass
from datetime import date

from ferret import spending as sp
from ferret.gmail.poll import gmail_connected
from ferret.history import card_label
from ferret.money import format_amount

CHART_H, BAR_W, BAR_GAP = 96, 28, 14
CHART_PAD = (252 - (6 * BAR_W + 5 * BAR_GAP)) // 2  # 7: centres six bars in the 252-wide viewBox


@dataclass(frozen=True)
class ChartBar:
    label: str  # "Oct"
    x: int
    y: int
    height: int
    current: bool


@dataclass(frozen=True)
class Chart:
    currency: str
    aria_label: str
    bars: list[ChartBar]


@dataclass(frozen=True)
class MerchantRow:
    merchant: str
    amount: str  # format_amount(...)
    width: int  # 2..100, bar length relative to the top merchant in the same currency


def month_label(month: str) -> str:
    return f"{date.fromisoformat(month + '-01'):%B %Y}"


def month_name(month: str) -> str:
    return f"{date.fromisoformat(month + '-01'):%B}"


def short_day(iso: str) -> str:
    return f"{(d := date.fromisoformat(iso)).day} {d:%b}"


def parse_card(raw: str) -> int | None:
    # The length cap keeps huge numbers away from SQLite.
    return int(raw) if raw.isdecimal() and len(raw) <= 9 else None


PAGE_SIZE = 50


def parse_offset(raw: str) -> int:
    # Same idea as parse_card: anything odd means "from the top".
    return int(raw) if raw.isdecimal() and len(raw) <= 6 else 0


def resolve_month(raw: str | None, available: list[str], today: date) -> str:
    if raw is not None:
        try:
            sp.month_bounds(raw)
            month_name(raw)
            month_name(sp.previous_month(raw))
            return raw
        except ValueError:
            pass
    return available[0] if available else f"{today:%Y-%m}"


def month_options(available: list[str], today: date, selected: str) -> list[tuple[str, str]]:
    # The current month is always offered so "no transactions yet" is reachable.
    values = sorted(set(available) | {f"{today:%Y-%m}", selected}, reverse=True)
    return [(v, month_label(v)) for v in values]


def source_line(summary: sp.AlertSummary) -> str:
    if summary.accounts == 0:
        return "No alert emails yet"
    n, d = summary.accounts, date.fromisoformat(summary.last_alert)
    return (
        f"From alert emails for {n} account{'' if n == 1 else 's'} · last alert {d.day} {d:%b %Y}"
    )


def comparison(total: sp.CurrencyTotal, previous_name: str) -> str:
    cur = total.currency
    if total.previous_minor is None:
        text = f"Nothing in {previous_name} to compare"
    else:
        diff = total.spent_minor - total.previous_minor
        if diff > 0:
            text = f"{format_amount(diff, cur)} more than {previous_name}"
        elif diff < 0:
            text = f"{format_amount(-diff, cur)} less than {previous_name}"
        else:
            text = f"Same as {previous_name}"
    n = total.count
    return f"{text} · {n} transaction{'' if n == 1 else 's'}"


def chart(currency: str, series: list[sp.MonthBar], current: str) -> Chart:
    top = max([b.spent_minor for b in series] + [1])
    bars = []
    for i, b in enumerate(series):
        h = max(0, round(b.spent_minor * CHART_H / top))
        if b.spent_minor > 0:
            h = max(h, 2)
        x = CHART_PAD + i * (BAR_W + BAR_GAP)
        bars.append(ChartBar(month_label(b.month)[:3], x, CHART_H - h, h, b.month == current))
    values = ", ".join(
        f"{month_label(b.month)} {format_amount(b.spent_minor, currency)}" for b in series
    )
    return Chart(currency, f"Spending per month in {currency}: {values}", bars)


def merchant_rows(merchants: list[sp.MerchantTotal]) -> dict[str, list[MerchantRow]]:
    tops: dict[str, int] = {}
    grouped: dict[str, list[MerchantRow]] = {}
    for m in merchants:
        top = tops.setdefault(m.currency, max(m.spent_minor, 1))
        width = min(100, max(2, round(m.spent_minor * 100 / top)))
        grouped.setdefault(m.currency, []).append(
            MerchantRow(m.merchant, format_amount(m.spent_minor, m.currency), width)
        )
    return grouped


ACCOUNT_NOUNS = {"INR": ("India card", "India cards"), "AED": ("UAE account", "UAE accounts")}


def resolve_currency(raw: str, currencies: list[str]) -> str | None:
    if raw in currencies:
        return raw
    return currencies[0] if currencies else None


def card_options(user_db, currency: str) -> list[tuple[int, str]]:
    rows = user_db.execute(
        "SELECT c.id, c.bank, c.nickname, c.last4 FROM cards c WHERE EXISTS "
        "(SELECT 1 FROM transactions t WHERE t.card_id = c.id AND t.source = 'alert' "
        "AND t.currency = ?) "
        "ORDER BY c.id",
        (currency,),
    )
    return [(r["id"], card_label(r["bank"], r["nickname"], r["last4"])) for r in rows]


def resolve_card(raw: str, options: list[tuple[int, str]]) -> int | None:
    card_id = parse_card(raw)
    return card_id if card_id in {i for i, _ in options} else None


def also_lines(user_db, month: str, currency: str) -> list[dict]:
    accounts: dict[str, int] = {}
    for c in sp.card_totals(user_db, month):
        accounts[c.currency] = accounts.get(c.currency, 0) + 1
    lines = []
    for t in sp.totals(user_db, month):
        if t.currency == currency:
            continue
        one, many = ACCOUNT_NOUNS.get(
            t.currency, (f"{t.currency} account", f"{t.currency} accounts")
        )
        n = accounts.get(t.currency, 0)
        lines.append(
            {
                "currency": t.currency,
                "amount": format_amount(t.spent_minor, t.currency),
                "noun": f"{n} {one if n == 1 else many}",
            }
        )
    return lines


def resolve_filters(
    user_db, raw_month: str | None, raw_currency: str, raw_card: str, today: date
) -> tuple[str, str | None, int | None]:
    month = resolve_month(raw_month, sp.months_with_data(user_db), today)
    currency = resolve_currency(raw_currency, sp.account_currencies(user_db))
    if currency is None:
        return month, None, None
    return month, currency, resolve_card(raw_card, card_options(user_db, currency))


def tx_page(
    user_db, month: str, currency: str | None, card_id: int | None, q: str, offset: int
) -> dict:
    q = q.strip()[:100]
    found = sp.transactions(
        user_db, month, card_id, q, limit=PAGE_SIZE + 1, offset=offset, currency=currency
    )
    return {
        "rows": found[:PAGE_SIZE],
        "more": len(found) > PAGE_SIZE,
        "next_offset": offset + PAGE_SIZE,
        "q": q,
        "month": month,
        "currency": currency,
        "card_id": card_id,
        "month_name": month_name(month),
    }


def build_page(
    user_db, raw_month: str | None, raw_currency: str, raw_card: str, today: date, q: str = ""
) -> dict:
    if not sp.has_alerts(user_db):
        if not gmail_connected(user_db):
            return {"state": "first_run"}
        return {"state": "no_alerts", "source_line": "No alert emails yet"}
    month, currency, card_id = resolve_filters(user_db, raw_month, raw_currency, raw_card, today)
    available = sp.months_with_data(user_db)
    previous_name = month_name(sp.previous_month(month))
    found = sp.totals(user_db, month, card_id, currency=currency)
    total = found[0] if found else None
    ctx = {
        "month": month,
        "month_name": month_name(month),
        "months": month_options(available, today, month),
        "currency": currency,
        "currencies": sp.account_currencies(user_db),
        "cards": card_options(user_db, currency),
        "card_id": card_id,
        "source_line": source_line(sp.alert_summary(user_db)),
        "total": total,
        "compare": comparison(total, previous_name) if total else None,
        "also": also_lines(user_db, month, currency),
        "q": q.strip()[:100],
    }
    if total is None:
        return {**ctx, "state": "no_transactions"}
    by_account = sp.card_totals(user_db, month, card_id, currency=currency)
    series = sp.monthly_series(user_db, month, card_id, currency=currency)
    merchants = merchant_rows(sp.top_merchants(user_db, month, card_id, currency=currency))
    bank_of = {r["id"]: r["bank"] for r in user_db.execute("SELECT id, bank FROM cards")}
    banks = sorted({bank_of[c.card_id] for c in by_account})
    return {
        **ctx,
        "state": "main",
        "card_totals": by_account,
        "banks": ", ".join(banks),
        "chart": chart(currency, series[currency], month),
        "merchants": merchants.get(currency, []),
        **tx_page(user_db, month, currency, card_id, q, 0),
    }
