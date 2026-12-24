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


def enbd_debit_card(
    merchant="Green Leaf Market, Dubai", amount="120.00", account="3307", day="12-Oct-2026"
):
    return enbd_email(
        f"Dear Sam Rivera, Purchase of AED {amount} with your Debit Card ending 5532 linked to"
        f" Account ending {account} at {merchant} on {day} 08:15."
        " Available balance is AED 8,420.10."
    )


def enbd_bill_payment(
    payee="Dubai Water Utility", amount="310.75", account="3307", day="13-Oct-2026"
):
    return enbd_email(
        f"Dear Sam Rivera, Bill payment of AED {amount} to {payee} from your Account ending"
        f" {account} on {day} was successful."
    )


def enbd_transfer_out(payee="Jordan Lee", amount="1,500.00", account="3307", day="15-Oct-2026"):
    return enbd_email(
        f"Dear Sam Rivera, AED {amount} has been transferred from your Account ending {account}"
        f" to {payee} on {day}."
    )


ENBD_SALARY = enbd_email(
    "Dear Sam Rivera, Your salary of AED 18,000.00 from Northwind Trading LLC has been credited"
    " to your Account ending 3307 on 28-Oct-2026."
)
ENBD_TRANSFER_IN = enbd_email(
    "Dear Sam Rivera, AED 750.00 has been credited to your Account ending 3307 from Alex Morgan"
    " on 20-Oct-2026."
)
