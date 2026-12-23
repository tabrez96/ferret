---
id: S02
name: Spending
purpose: See what you spent this month, per account, at which merchants, and every transaction
size: 1280x800
---

## Content and actions
- Every transaction on this screen comes from a bank alert email: the Emirates NBD savings account, the Emirates NBD
  credit card, and Indian credit cards. There are no statement uploads. Alert transactions are taken on the bank's
  word and are not reconciled, so the screen says so plainly (see "Not verified" below).
- Header: title, source line ("From alert emails for 3 accounts · last alert 28 Oct 2026"), currency switch, month
  picker and account filter. All three apply to every panel.
- Currency switch (AED | INR): a two-button group (`aria-pressed`). Shown only when the user has accounts in more
  than one currency. Every panel shows one currency at a time; amounts in different currencies are never added
  together. The account filter lists only accounts in the chosen currency ("All AED accounts" or one account).
- Total card: amount spent in the month, comparison with the previous month, transaction count. Neutral chip
  "From alert emails, not verified" and one muted line: "Taken as your banks sent them; there's no statement to check
  them against." When the other currency has spending this month, the line adds "Also INR 24,380.00 on 2 India cards";
  the amount is a link that switches the currency.
- By account: total per account for the month (savings account and each card), with the bank name and the note
  "Money coming in, like salary, isn't counted."
- Last 6 months: bar chart in the chosen currency (the heading says which), current month highlighted in amber; text
  equivalent in `aria-label`.
- By category (left column, above Top merchants): every category with spending in the month, largest first, in the
  chosen currency. Each row: name and amount; when a limit is set, a bar and "Limit AED 2,000" with the percentage
  used. At 80% or more the bar turns warn and the row shows the chip "Near limit · 86%"; over the limit the bar is
  full in danger and the chip says "Over by AED 412.00". The chip words carry the meaning; colour only repeats it.
  Without a limit the row says "No limit" and has no bar. Categories with nothing spent are left out. The link
  "Limits and categories" opens S06. The bars are `aria-hidden`; the text says everything.
- Top merchants: top 5 by amount with bars and numbers (an ordered list, readable without the bars).
- Transactions: date, merchant, category, account, amount, newest first; the category is a small button showing its
  name ("Category: Groceries. Change category") that opens the change-category dialog; search by merchant or amount. Under each merchant
  name, a second muted line reads "from alert email, not verified". Refunds and credits on cards show a "Refund" chip,
  a leading minus and ok colour, and are subtracted from the total. 50 rows per page, then "Show more".

### Changing a category (`states/change-category.html`)
- Dialog: title "Change category", the transaction (merchant, date, amount), the categories as radio buttons in two
  columns with the current one selected, and a note: "Ferret will remember this for Spinneys Jumeirah: its 14
  earlier transactions and every new one go to Dining. You can undo it on the Categories page." Save or Cancel.
- Saving moves every transaction from that merchant name (all months, both currencies) and all new ones, and updates
  the totals on the page. The rule shows on S06 under "Merchants you moved".
- Focus is trapped in the dialog, Esc cancels, and focus goes back to the category button.

### What counts as spending
- Card purchases and money going out of the savings account (debit card, bill payments, transfers out) count.
- Card refunds subtract. Money coming into the savings account (salary, transfers in) is not spending and is left out.
- A new card or account appears on its own when its first alert arrives; there is nothing to add by hand.
- If the bank never sent an alert, or it never reached Gmail, that transaction is missing. Ferret can't tell.

## States
- Main (`screen.html`): October, AED selected, two Emirates NBD accounts, with INR spending on India cards noted.
- First run (`states/empty.html`): "Let's find your spending" with one action, Connect Gmail; the supported sources
  listed and a reminder to turn on email alerts in the bank's app. (The upload option is gone.)
- Gmail connected, no alerts found yet: panels replaced by "No alert emails found yet. New ones show up within a few
  hours of a payment." with a link to S03.
- Month with no transactions: "No transactions in November yet."
- Loading: grey skeleton blocks in each card, no spinners.
- No limits set yet: By category shows amounts only ("No limit" on each row) and a muted line under the heading:
  "Set a monthly limit for any category on the Categories page."
- Search with no results: "No transactions match "xyz" in October."
- INR selected: the same layout with INR amounts, India cards and INR limits only (no separate mockup).
- Dark theme: `states/dark.html` shows the main state with the dark tokens. The app follows the system setting; every
  state above has a dark version through the same tokens.

## Notes and open questions
- Categories come from built-in merchant rules, plus the user's own changes; no AI service sees transactions.
- Near-limit threshold is 80% of the limit, the same on S02 and S06.
- Month is the calendar month of the transaction date.
- The label is on every row on purpose: it travels with the transaction when someone reads the table alone, and it
  leaves room for statement-checked rows later without a redesign.
- The sidebar still shows "Statements" (S03). S03, S04 and S05 still describe uploads, statement passwords and
  reconciliation and need their own change to match alert-only sources.
- Which Indian banks' alert emails are read first is not decided; the first-run copy says "credit cards from Indian
  banks" until it is.

## Change log
- First version.
- Added the dark theme (follows the system setting) and moved all colours to theme tokens; replaced the older ferret drawing in the page with the approved mark. Asked for in design review.
- Sidebar and header mark replaced with the redrawn logo (ferret leaping as a check mark), after the original logo was sent back for something stronger.
- Logo redrawn as a flat ferret silhouette without face details, for a more modern look; sidebar and header mark updated in every state (requested in design review).
- Statement uploads removed; transactions now come only from bank alert emails (UAE savings account, UAE credit card, India cards). Every transaction is labelled "from alert email, not verified"; reconciled-statement and password chips removed; "By card" became "By account"; added the AED | INR currency switch; first run offers Connect Gmail only (ticket T-323).
- Added the By category panel with monthly limits (near at 80%, over), a Category column with a change-category dialog (`states/change-category.html`), and Categories in the sidebar; Top merchants moved under By category (ticket T-330).
