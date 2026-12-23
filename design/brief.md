# Ferret
Your personal finance manager, with no manual entry.

## Problem
People with cards and bank accounts have no clear view of their money: what they spend, where it goes, and how it changes month to month. Personal finance apps expect transactions to be typed in by hand, which is a chore, so it never gets done. The owner has this problem and so do their friends. Banks already email an alert for every transaction, but those alerts sit in the inbox one by one and nothing turns them into usable data.

Ferret is meant to grow into a full personal finance manager that needs no manual entry. The MVP below is its first part: spending visibility for cards and accounts, built from bank alert emails. Later features will be added to this brief as they are decided.

Evidence: first-hand need from the owner and friends. No market numbers have been gathered, and none are claimed here.

## Users & buyer
- Users: the owner and friends first, then anyone with cards or accounts from supported banks in India or the UAE, through a hosted multi-user service.
- Buyer: nobody. The product is free and open source.

## Competition
- India: LabhPay, StatementGPT, StmtSnap, FinAnalyser, Parsify, plus open-source parsers for HDFC, ICICI and SBI.
- UAE: Emirates NBD statement converters (the password format is known).
- Global: Parsio, Skwad, Sortlumo and Prism mostly rely on bank-linking (Plaid) or email parsing.
- Gap: none found combines Gmail alert ingestion across UAE and Indian accounts, per-user encryption and an MCP server. This comes from a search, not an exhaustive survey.

## MVP scope
- Login, with a separate database per user.
- One source: bank alert emails, read from Gmail. Transactions come only from these alerts, for:
  - the UAE savings account (Emirates NBD): money going out (debit card, bill payments, transfers out); money coming in is not spending and is left out;
  - the UAE credit card (Emirates NBD): purchases and refunds;
  - India credit cards: as many as the owner adds. A card appears on its own when its first alert arrives.
- Every alert transaction is shown with the label "from alert email, not verified" (S02).
- Statement reconciliation applies to statements only: opening balance plus transactions must equal the closing balance and the statement totals, exactly to the fil (or paisa). Email transactions are taken on the bank's word: there is no statement to check them against, so they are never reconciled.
- Parsed transactions (dates, merchants, amounts, account) are kept. The alert email itself is not stored.
- Amounts in different currencies (AED, INR) are never added together; S02 shows one currency at a time.
- Per-user encryption at rest, with the key kept apart from the database.
- Account deletion wipes that user's data and the Gmail connection.
- No passwords, tokens or raw email text in logs.
- Categories: every transaction gets a category automatically from the merchant, using built-in rules (groceries,
  dining, transport, fuel, shopping, bills and utilities, entertainment, travel, health, transfers, other). No AI
  service sees the transactions.
- The user can change a transaction's category; Ferret remembers it for that merchant and applies it to past and
  future transactions from that merchant. The user can add, rename and remove categories; removing one moves its
  transactions to Other (S02, S06).
- A monthly spend limit per category, set per currency (AED and INR are separate and never added together). S02 shows
  spending by category for the month with progress against each limit; near the limit (80%) and over it are marked
  with words, never by colour alone. Limits and categories are managed on S06.
- Read-only MCP server so AI chatbots can query transactions, totals, categories, category totals and limits. It has
  no write actions.
- Testing: real alert emails stay on the owner's machine, git-ignored and never in the repo. Tests use synthetic alert emails that copy each bank's format with invented names, merchants and amounts, one set per bank before its alert reader counts as done.

## Out of scope
- Manual transaction entry.
- Chat inside the product (chatbots connect through MCP).
- MCP write actions (categorize, set limits, flag, export).
- Bank-linking (Plaid and similar).
- Payments and pricing.
- Banks beyond the list above.
- Statement uploads (PDF) and statement emails as a source of transactions.
- The Emirates NBD statement parser.
- Statement passwords.
- Checking alert transactions against anything else.

## Pricing hypothesis
Free and open source. There is no revenue, so the cost of hosting the service is a risk (see below).

## Success metrics
- Alert accuracy: every one of the owner's real alert emails for the three source types is read with the right date, merchant, amount, currency and account.
- Each new bank ships only after its synthetic alert set passes.
- New alerts show on S02 within a few hours with nothing for the user to do.
- Adoption targets (users, statements per month) at 30/90/180 days are not set yet and are listed as an open point.

## Risks
- Alerts are unverified: a missed, late or duplicated alert, or one the bank never sent, gives wrong totals and Ferret cannot tell. Alerts may also leave out fees, interest and foreign-currency adjustments that only a statement shows. S02 labels every transaction "from alert email, not verified" so nobody mistakes the numbers for checked ones.
- Email alerts must be turned on: some banks send SMS alerts by default, and email alerts must be switched on in the bank's app.
- Alert format drift: banks change alert wording, so each alert reader needs ongoing maintenance.
- Gmail API verification and quotas: reading mail needs a sensitive-scope review by Google, which can delay or limit the Gmail source.
- Trust: users must trust a hosted service with financial data, and any breach would be serious.
- Hosting cost: a free hosted service has no revenue to cover infrastructure.
- No reconciliation for alerts: the fil-exact check applies to statements only, so a misread alert is not caught by a total.
- Legal and regulatory: handling financial data in India and the UAE may carry obligations that haven't been reviewed.
- Name overlap: "Ferret" is a common word and is likely used by other software projects (for example, I recall a database called FerretDB). This could affect search visibility and package names. Not checked.

## Open points
- Which Indian banks' alert emails are read first.
- S03 (Statements), S04 (Statement password) and S05 (Settings) still describe uploads, statement passwords and reconciliation; they need their own change to match alert-only sources.
- Success metrics for adoption at 30/90/180 days.
- Login method (email and password, magic link, SSO).
- Hosting plan and who covers the cost.
- Availability of the repo, domain and package names for "Ferret" hasn't been checked.

## Runner-up ideas
- None. This is the owner's own idea and no alternatives were explored.
