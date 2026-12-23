---
id: S06
name: Categories
purpose: Set a monthly spend limit per category and keep the list of categories the way you want it
size: 1280x800
---

## Content and actions
- Sidebar item "Categories", between Spending and Statements. Also reached from the "Limits and categories" link on
  S02's By category panel and the "Categories page" mention in S02's change-category dialog.
- Header: title, one line on how sorting works, currency switch (AED | INR, `aria-pressed`) and "Add category"
  (primary). The switch is shown only when the user has accounts in more than one currency; it chooses which
  currency's limits the table shows and edits. AED and INR limits are separate and never added or converted.
- Monthly limits card (a form), one row per category, in the order of the built-in list, then the user's own
  categories, then Other last:
  - Category name (row header).
  - Spent in the selected month so far, in the selected currency (always the current month on this screen).
  - Status: the percentage used; "Near limit · 86%" warn chip at 80% or more; "Over by AED 412.00" danger chip when
    over; "—" when there is no limit. Same words and thresholds as S02.
  - Monthly limit: amount field with the currency code in front, right-aligned, `inputmode="decimal"`, labelled
    "Monthly limit for Groceries, AED". Empty means no limit (placeholder "No limit").
  - Rename and Remove text buttons. Other has neither ("Always kept"): it is where unmatched and orphaned
    transactions go.
  - Footer: "Removing a category moves its transactions to Other." and "Save limits" (primary). Saving shows
    "Limits saved." next to the button (`role="status"`) and S02 picks them up at once.
- Merchants you moved: every merchant whose category the user changed on S02: merchant, category, number of
  transactions, and "Back to automatic", which drops the rule and puts that merchant's transactions, past and new,
  back on the built-in rules.
- Add category (`states/add.html`): dialog with a name field (1 to 30 characters), Cancel, Add category. A new
  category starts empty and has no limits. Rename uses the same dialog titled "Rename category" with the current
  name filled in and the button "Save"; renaming keeps transactions, rules and limits.
- Remove category (`states/remove.html`): alert dialog "Remove Fuel?" with how many transactions (all months) move to
  Other, and that its AED and INR limits are deleted. "Remove category" (danger) or Cancel. Built-in categories can
  be removed too; their merchants then fall to Other.

## States
- Main (`screen.html`): AED selected, October 2026; limits on six categories, Groceries near its limit, Shopping
  over; one user category (Kids); three moved merchants.
- Add category with a duplicate name (`states/add.html`): "You already have a category called Dining. Try another
  name." tied to the field (`aria-describedby`, `role="alert"`). Names are compared without case. An empty name
  says "Give the category a name."
- Remove category (`states/remove.html`).
- Limit field error: a value that isn't an amount above zero shows under the field "Enter an amount, like 1500, or
  leave it empty for no limit." and nothing is saved until it is fixed.
- No moved merchants: the second card reads "When you change a transaction's category on Spending, the merchant
  shows up here."
- No transactions yet (Gmail not connected): the limits table still shows with AED 0.00 spent, so limits can be set
  ahead of time.
- INR selected: the same table with INR amounts and INR limits.
- Loading: grey skeleton rows, no spinners.
- Dark theme: `states/dark.html`, the main state with the dark tokens.

## Notes and open questions
- A new screen rather than a section on S05: twelve rows of limits plus the merchant rules would bury Settings, and
  S05 is due its own rework for alert-only sources.
- Categories are guessed from the merchant name by built-in rules inside Ferret. No AI service sees transactions.
- Limits are monthly, by calendar month of the transaction date, like S02. They don't carry over.
- Refunds subtract from their category, so a category can drop back under its limit.
- The chatbot (read-only MCP) can read categories, category totals and limits; it can't change any of them.

## Change log
- First version: categories, monthly limits per currency, merchant rules (ticket T-330).
