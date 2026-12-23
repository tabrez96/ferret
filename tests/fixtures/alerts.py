"""Synthetic bank alert emails. All names, merchants and amounts are invented."""

from ferret.gmail.client import AlertEmail

SENDER = "Emirates NBD <alerts@emiratesnbd.com>"


def enbd_email(
    text: str, *, subject="Transaction alert", sender=SENDER, received_at=1_792_000_000
) -> AlertEmail:
    return AlertEmail(sender=sender, subject=subject, received_at=received_at, text=text)


def enbd_purchase(
    merchant="Palm Grove Cafe, Dubai",
    amount="245.50",
    currency="AED",
    last4="4821",
    day="14-Oct-2026",
) -> AlertEmail:
    return enbd_email(
        f"Dear Sam Rivera, Purchase of {currency} {amount} with your Credit Card ending {last4}"
        f" at {merchant} on {day} 19:42. Available credit limit is AED 12,754.50."
    )


def enbd_refund(merchant="Harbor Books", amount="89.00", last4="4821", day="16-Oct-2026"):
    return enbd_email(
        f"Dear Sam Rivera, A refund of AED {amount} from {merchant} has been credited to your"
        f" Credit Card ending {last4} on {day} 10:05."
    )


ENBD_OTP = enbd_email(
    "Your one-time password for your Credit Card ending 4821 is 482913. Do not share it.",
    subject="One-time password",
)
ENBD_MARKETING = enbd_email(
    "Earn double points this weekend with your Emirates NBD Credit Card. Terms apply.",
    subject="Weekend offer",
)
