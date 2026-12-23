import logging

from ferret import control, jobs, worker
from ferret.alerts.emirates_nbd import READER
from ferret.gmail.client import GmailError
from ferret.gmail.poll import (
    FIRST_LOOKBACK_SECONDS,
    OVERLAP_SECONDS,
    POLL_INTERVAL_SECONDS,
    poll_gmail,
)
from tests.fixtures.alerts import ENBD_MARKETING, ENBD_OTP, enbd_purchase, enbd_refund
from tests.fixtures.fake_gmail import FakeGmail, connect_gmail

TOKEN = "1//refresh-" + "x" * 40


def make_ctx(conn, kek, user, clock, fake):
    return worker.WorkerContext(
        control=conn,
        kek=kek,
        users_dir=user.users_dir,
        pending_dir=user.pending_dir,
        clock=clock,
        readers=[READER],
        gmail_factory=lambda token: fake,
    )


def run_poll(conn, ctx, user, clock):
    jobs.enqueue(conn, "gmail_poll", user_id=user.user_id, now=clock())
    while worker.run_once(ctx):
        pass


def setup(conn, kek, user, clock, *, messages=None, **account):
    fake = FakeGmail()
    fake.messages = {"msg-1": enbd_purchase()} if messages is None else messages
    connect_gmail(user.db, user.dek, TOKEN, now=clock(), **account)
    return fake, make_ctx(conn, kek, user, clock, fake)


def gmail_polls(conn, status):
    rows = conn.execute(
        "SELECT run_after FROM jobs WHERE kind = 'gmail_poll' AND status = ?", (status,)
    ).fetchall()
    return [r["run_after"] for r in rows]


QUERY = "from:emiratesnbd.com -has:attachment"


def count(user, table):
    return user.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_purchase_alert_stored_as_transaction(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock)
    run_poll(conn, ctx, user, clock)
    rows = user.db.execute(
        "SELECT source, gmail_message_id, posted_on, merchant, amount_minor, currency, is_credit"
        " FROM transactions"
    ).fetchall()
    assert [tuple(r) for r in rows] == [
        ("alert", "msg-1", "2026-10-14", "Palm Grove Cafe, Dubai", 24550, "AED", 0)
    ]
    cards = user.db.execute("SELECT bank, last4, kind FROM cards").fetchall()
    assert [tuple(c) for c in cards] == [("Emirates NBD", "4821", "card")]


def test_refund_alert_stored_as_credit(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock, messages={"msg-1": enbd_refund()})
    run_poll(conn, ctx, user, clock)
    assert user.db.execute("SELECT is_credit, amount_minor FROM transactions").fetchone()[:] == (
        1,
        8900,
    )


def test_same_message_never_fetched_twice(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock)
    run_poll(conn, ctx, user, clock)
    clock.advance(POLL_INTERVAL_SECONDS)
    while worker.run_once(ctx):
        pass
    assert len(fake.queries) == 2
    assert fake.fetched == ["msg-1"]
    assert count(user, "transactions") == 1
    assert user.db.execute("SELECT message_id FROM gmail_seen").fetchall()[0][0] == "msg-1"


def test_same_message_twice_stores_once(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock)

    def poll():
        return poll_gmail(
            user.db, user.dek, gmail_factory=ctx.gmail_factory, now=clock(), readers=ctx.readers
        )

    assert poll() == 1
    user.db.execute("DELETE FROM gmail_seen")
    user.db.commit()
    assert poll() == 0
    assert count(user, "transactions") == 1


def test_non_transaction_email_stores_nothing(conn, kek, user, clock):
    messages = {"msg-1": ENBD_OTP, "msg-2": ENBD_MARKETING}
    fake, ctx = setup(conn, kek, user, clock, messages=messages)
    run_poll(conn, ctx, user, clock)
    assert count(user, "transactions") == 0
    assert count(user, "cards") == 0
    seen = {r[0] for r in user.db.execute("SELECT message_id FROM gmail_seen")}
    assert seen == {"msg-1", "msg-2"}


def test_poll_submits_no_statements(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock)
    run_poll(conn, ctx, user, clock)
    assert count(user, "statements") == 0
    assert (
        conn.execute("SELECT COUNT(*) FROM jobs WHERE kind = 'parse_statement'").fetchone()[0] == 0
    )
    assert not list((user.pending_dir / user.user_id).glob("*"))


def test_alert_content_never_logged(conn, kek, user, clock, caplog):
    caplog.set_level(logging.DEBUG)
    messages = {"msg-1": enbd_purchase(), "msg-2": enbd_refund()}
    fake, ctx = setup(conn, kek, user, clock, messages=messages)
    run_poll(conn, ctx, user, clock)
    assert count(user, "transactions") == 2
    secrets = ["Palm Grove Cafe", "Harbor Books", "245.50", "24550", "89.00", "Sam Rivera", "4821"]
    secrets += [m.text for m in messages.values()]
    for secret in secrets:
        assert secret not in caplog.text
    assert "stored" in caplog.text


def test_revoked_token_sets_stopped_and_stops_polling(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock, last_checked_at=clock.now - 100)
    fake.revoked = True
    run_poll(conn, ctx, user, clock)
    row = user.db.execute("SELECT status, last_checked_at FROM gmail_account").fetchone()
    assert row["status"] == "stopped"
    assert row["last_checked_at"] == clock.now - 100
    assert gmail_polls(conn, "done") == [clock.now]
    assert gmail_polls(conn, "queued") == []


def test_poll_reschedules_once_in_6_hours(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock)
    run_poll(conn, ctx, user, clock)
    assert gmail_polls(conn, "queued") == [clock.now + POLL_INTERVAL_SECONDS]
    run_poll(conn, ctx, user, clock)
    assert gmail_polls(conn, "queued") == [clock.now + POLL_INTERVAL_SECONDS]


def test_failed_poll_still_reschedules(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock, last_checked_at=clock.now - 100)
    fake.error = GmailError("down")
    run_poll(conn, ctx, user, clock)
    assert len(gmail_polls(conn, "failed")) == 1
    assert gmail_polls(conn, "queued") == [clock.now + POLL_INTERVAL_SECONDS]
    last = user.db.execute("SELECT last_checked_at FROM gmail_account").fetchone()[0]
    assert last == clock.now - 100


def test_search_query_uses_since(conn, kek, user, clock):
    checked = clock.now - 5000
    fake, ctx = setup(conn, kek, user, clock, last_checked_at=checked, messages={})
    run_poll(conn, ctx, user, clock)
    assert fake.queries == [f"{QUERY} after:{checked - OVERLAP_SECONDS}"]


def test_first_search_looks_back_from_connection(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock, messages={})
    run_poll(conn, ctx, user, clock)
    since = clock.now - FIRST_LOOKBACK_SECONDS
    assert fake.queries == [f"{QUERY} after:{since}"]


def test_same_query_runs_once(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock, messages={})
    ctx.readers = [READER, READER]
    run_poll(conn, ctx, user, clock)
    assert len(fake.queries) == 1


def test_stopped_account_not_polled(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock, status="stopped")
    ctx.gmail_factory = lambda token: (_ for _ in ()).throw(AssertionError("called"))
    run_poll(conn, ctx, user, clock)
    assert gmail_polls(conn, "queued") == []
    assert gmail_polls(conn, "done") == [clock.now]


def test_no_account_not_polled(conn, kek, user, clock):
    ctx = make_ctx(conn, kek, user, clock, FakeGmail())
    run_poll(conn, ctx, user, clock)
    assert gmail_polls(conn, "queued") == []


def test_unconfigured_google_skips_poll(conn, kek, user, clock, caplog):
    fake, ctx = setup(conn, kek, user, clock)
    ctx.gmail_factory = None
    run_poll(conn, ctx, user, clock)
    assert gmail_polls(conn, "done") == [clock.now]
    assert gmail_polls(conn, "queued") == []
    assert "not configured" in caplog.text


def test_refresh_token_never_logged(conn, kek, user, clock, caplog):
    caplog.set_level(logging.DEBUG)
    fake, ctx = setup(conn, kek, user, clock, messages={})
    run_poll(conn, ctx, user, clock)
    fake.revoked = True
    clock.advance(POLL_INTERVAL_SECONDS)
    while worker.run_once(ctx):
        pass
    user.db.execute("UPDATE gmail_account SET status = 'connected'")
    user.db.commit()
    fake.revoked = False
    fake.error = GmailError("down")
    clock.advance(POLL_INTERVAL_SECONDS)
    jobs.enqueue(conn, "gmail_poll", user_id=user.user_id, now=clock())
    while worker.run_once(ctx):
        pass
    assert "failed" in caplog.text
    assert TOKEN not in caplog.text
    ciphertext = user.db.execute("SELECT refresh_token_ciphertext FROM gmail_account").fetchone()[0]
    assert TOKEN.encode() not in ciphertext
    db_file = user.users_dir / f"{user.user_id}.db"
    assert TOKEN.encode() not in db_file.read_bytes()


def test_poll_rescheduled_when_user_db_will_not_open(conn, kek, user, clock, monkeypatch):
    fake, ctx = setup(conn, kek, user, clock)

    def broken(*args, **kwargs):
        raise OSError("disk")

    monkeypatch.setattr(worker, "open_user_db", broken)
    run_poll(conn, ctx, user, clock)
    assert gmail_polls(conn, "failed") == [clock()]
    assert gmail_polls(conn, "queued") == [clock() + POLL_INTERVAL_SECONDS]


def test_poll_not_rescheduled_for_deleted_user(conn, kek, user, clock):
    fake, ctx = setup(conn, kek, user, clock)
    control.delete_user(conn, user.user_id)
    run_poll(conn, ctx, user, clock)
    assert gmail_polls(conn, "failed") == [clock()]
    assert gmail_polls(conn, "queued") == []
