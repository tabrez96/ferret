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


def india_email(sender: str, text: str, subject="Transaction alert") -> AlertEmail:
    return AlertEmail(sender=sender, subject=subject, received_at=1_792_000_000, text=text)


HDFC_SENDER = "HDFC Bank InstaAlerts <alerts@hdfcbank.net>"
ICICI_SENDER = "ICICI Bank <credit_cards@icicibank.com>"
SBI_SENDER = "SBI Card <cardalerts@sbicard.com>"


def hdfc_purchase(merchant="Palm Grove Cafe", amount="245.50", last4="4821", day="14 Oct, 2026"):
    return india_email(
        HDFC_SENDER,
        f"Dear Customer, Rs.{amount} is debited from your HDFC Bank Credit Card ending {last4}"
        f" towards {merchant} on {day} at 19:42:10. If not you, call the number on your card.",
    )


def hdfc_refund(merchant="Harbor Books", amount="89.00", last4="4821", day="16 Oct, 2026"):
    return india_email(
        HDFC_SENDER,
        f"Dear Customer, Rs.{amount} has been credited to your HDFC Bank Credit Card ending"
        f" {last4} towards {merchant} on {day} at 10:05:33.",
    )


def icici_purchase(merchant="PALM GROVE CAFE", amount="1,245.00", last4="4821", day="Oct 14, 2026"):
    return india_email(
        ICICI_SENDER,
        f"Dear Customer, Your ICICI Bank Credit Card XX{last4} has been used for a transaction of"
        f" INR {amount} on {day} at 07:42 PM. Info: {merchant}. The Available Credit Limit is"
        " INR 98,755.00.",
    )


def icici_refund(merchant="HARBOR BOOKS", amount="89.00", last4="4821", day="Oct 16, 2026"):
    return india_email(
        ICICI_SENDER,
        f"Dear Customer, Your ICICI Bank Credit Card XX{last4} has been credited with INR {amount}"
        f" on {day}. Info: {merchant}.",
    )


def sbi_purchase(merchant="Palm Grove Cafe", amount="245.50", last4="4821", day="14/10/26"):
    return india_email(
        SBI_SENDER,
        f"Dear Cardholder, Rs.{amount} spent on your SBI Credit Card ending {last4} at {merchant}"
        f" on {day}. Not you? Call the number on your card.",
    )


def sbi_refund(merchant="Harbor Books", amount="89.00", last4="4821", day="16/10/26"):
    return india_email(
        SBI_SENDER,
        f"Dear Cardholder, Rs.{amount} refunded to your SBI Credit Card ending {last4} by"
        f" {merchant} on {day}.",
    )


# OTP, statement-ready and marketing emails per bank: none is a transaction.
HDFC_NOISE = (
    india_email(
        HDFC_SENDER, "OTP is 482913 for your HDFC Bank Credit Card ending 4821. Do not share."
    ),
    india_email(
        HDFC_SENDER,
        "Your HDFC Bank Credit Card ending 4821 statement for Oct 2026 is ready."
        " Total due Rs.4,500.00.",
    ),
    india_email(HDFC_SENDER, "Get 5x rewards on your HDFC Bank Credit Card ending 4821 this week."),
)
ICICI_NOISE = (
    india_email(
        ICICI_SENDER, "OTP is 482913 for your ICICI Bank Credit Card XX4821. Do not share."
    ),
    india_email(
        ICICI_SENDER,
        "Your ICICI Bank Credit Card XX4821 statement is ready. Total amount due is INR 4,500.00.",
    ),
    india_email(ICICI_SENDER, "Upgrade your ICICI Bank Credit Card XX4821 and earn bonus points."),
)
SBI_NOISE = (
    india_email(SBI_SENDER, "OTP is 482913 for your SBI Credit Card ending 4821. Do not share."),
    india_email(
        SBI_SENDER,
        "Your SBI Credit Card ending 4821 statement is ready. Total amount due Rs.4,500.00.",
    ),
    india_email(
        SBI_SENDER, "Win cashback on your SBI Credit Card ending 4821 this festive season."
    ),
)
