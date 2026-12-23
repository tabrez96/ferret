# Ferret: UX spec

Ferret is a personal finance manager with no manual entry. Its first part, designed here, turns the alert emails
your banks send after every payment into a clear view of what you spent. Sources: the Emirates NBD savings account, the Emirates NBD credit card, and Indian credit cards (as
many as you have). Alert transactions are taken on the bank's word and are not reconciled, so every one is labelled
"from alert email, not verified". There are no statement uploads.

## Users and primary jobs

Users: people with an Emirates NBD savings account or credit card and Indian credit cards, whose banks email them
an alert for each transaction. They are comfortable with web apps but do not want to do bookkeeping.

Primary jobs:
1. **See what I spent**: this month's total per currency, per account, per category against its monthly limit, top
   merchants, and every transaction.
2. **Get transactions in with no effort**: connect Gmail once; new alerts come in by themselves.
3. **Trust it**: know plainly that alert numbers are the bank's word, not checked, and control the Gmail connection
   and data.

A secondary job, now and then: keep categories and monthly limits the way you want them (S06), and fix a transaction's
category when the guess is wrong (S02).

Another secondary job, done once: connect an AI chatbot to Ferret (read-only MCP) to ask questions about spending.

## Information architecture

Web app, desktop first (1280 wide), single column layout below 768px. Left sidebar with four items:
Spending, Categories, Statements, Settings. The account email and the Ferret logo sit in the sidebar.

| ID  | Screen             | Reached from |
|-----|--------------------|--------------|
| S01 | Sign in            | Logged-out visit, sign out |
| S02 | Spending           | Default after sign in; sidebar "Spending" (alert transactions, one currency at a time) |
| S03 | Statements         | Sidebar "Statements"; first-run actions on S02 |
| S04 | Statement password | Dialog over S03 when a statement is locked and no password is saved, or the saved one fails |
| S05 | Settings           | Sidebar "Settings" (Gmail, saved passwords, AI chatbots, account) |
| S06 | Categories         | Sidebar "Categories"; "Limits and categories" on S02 (monthly limits per currency, add, rename, remove, merchants you moved) |

S03, S04 and S05 still describe statement uploads, statement passwords and reconciliation. With alert-only sources
they need their own change (see Open questions); S02 is already updated.

## Key flows

**First run**
1. S01: sign in with Google or with an email link.
2. S02 (states/empty.html): "Let's find your spending" with one action, Connect Gmail, and a reminder to turn on
   email alerts in the bank's app.
3. Connect Gmail: Google consent (read-only mail scope), then back to S03 with Gmail shown as connected and the
   first search for alert emails running.
4. Alerts are read; each card or account appears on its own with its first alert. S02 fills in, every transaction
   labelled "from alert email, not verified".

**Every day, hands-off (Gmail)**
1. The bank emails an alert after a payment. Ferret reads it within a few hours and saves the transaction.
2. The user opens S02 and sees it. No prompts.

**Two currencies**
1. With AED and INR accounts, S02 shows the AED | INR switch. Each panel shows one currency; totals are never added.
2. The total card notes the other currency's spending ("Also INR 24,380.00 on 2 India cards"); its link switches.

**Categories and limits**
1. Every transaction gets a category from built-in merchant rules inside Ferret (Groceries, Dining, Transport, Fuel,
   Shopping, Bills and utilities, Entertainment, Travel, Health, Transfers, Other). No AI service sees transactions.
2. S02 By category shows each category's spending for the month against its limit: "Near limit · 86%" from 80%,
   "Over by AED 412.00" when over.
3. Wrong guess: on S02 choose the transaction's category button (states/change-category.html), pick another, Save.
   Ferret remembers it for that merchant, past and future; S06 lists it under "Merchants you moved" with "Back to
   automatic".
4. S06: choose the currency, type monthly limits (empty means none), Save limits. Add category, Rename, or Remove
   (states/remove.html; its transactions move to Other, which can't be removed).

**Manage data**: S05. Disconnect Gmail, create or revoke the chatbot token, delete the account
(S05 states/delete-account.html, type DELETE to confirm).

## Design system

### Themes: light and dark
Ferret has a light and a dark theme and follows the system setting (`prefers-color-scheme`). There is no in-app
switch: whatever the operating system or browser is set to, Ferret matches it, and it changes live if the system
changes. Set `color-scheme: light dark` on `:root` so native controls (selects, scrollbars, date pickers) match.

All colours are CSS custom properties defined once on `:root`, with the dark values in a
`@media (prefers-color-scheme: dark)` block. Components only use tokens, never raw hex. Every mockup carries the
same token block; each screen has `states/dark.html` showing it in the dark theme.

Dark theme is warm charcoal, not pure black, so the amber brand still feels friendly. In dark, accents get lighter
(not more saturated) and tints become deep, low-contrast washes.

### Colours
| Token | Light | Dark | Use |
|-------|-------|------|-----|
| ink | `#1C2430` | `#ECE6DC` | Primary text |
| ink-muted | `#5B6472` | `#A9B0BB` | Secondary text (7.0:1 on paper light, 7.1:1 on surface dark) |
| paper | `#FAF7F2` | `#14181F` | App background |
| surface | `#FFFFFF` | `#1E242D` | Sidebar, cards, tables, dialogs, inputs |
| line | `#E6E0D6` | `#343B46` | Borders, dividers |
| line-soft | `#F0EBE3` | `#2A3039` | Row dividers inside tables and cards |
| field-line | `#CFC6B8` | `#4A525E` | Input borders |
| btn-line | `#D6CEC1` | `#4A525E` | Secondary button border |
| amber | `#C9772F` | `#D98A45` | Brand colour: charts, current-month bar, decorative only (not for text) |
| amber-strong | `#9A4F14` | `#F0A866` | Links, text buttons, icons, focus ring (6.0:1 on white; 7.8:1 on dark surface) |
| accent-fill / on-accent | `#9A4F14` / `#FFFFFF` | `#E39A5B` / `#14181F` | Primary button fill and its text (7.6:1 in dark) |
| amber-tint / amber-ink | `#FBEBD9` / `#7A3D0E` | `#3A2A1C` / `#F6C08E` | Selected nav item background / text |
| amber-track / amber-past / amber-edge | `#F3E6D6` / `#EAD9C4` / `#E8C9A6` | `#2E2A26` / `#4A3D30` / `#6A4A2C` | Bar tracks, past-month bars, drop-zone edge |
| ok / ok-tint | `#1F7A5A` / `#E3F2EB` | `#5CC79C` / `#173328` | Reconciled, connected, refunds |
| warn / warn-tint | `#8A5A00` / `#FFF3D6` | `#E8B44C` / `#3A2E12` | Needs password, waiting |
| danger / danger-tint | `#B42318` / `#FDE8E6` | `#F38A80` / `#3D1C1A` | Didn't add up, errors (text and chips) |
| danger-fill | `#B42318` | `#E0655A` | Danger button fill (text is on-accent) |
| danger-wash / danger-edge | `#FFF8F7` / `#F4C2BD` | `#2A1B1A` / `#6B2C27` | Error panels and their border |
| neutral-tint | `#EFEBE4` | `#2C333D` | Neutral chips (Reading…, Bank not supported yet) |
| backdrop / shadow | `rgba(28,36,48,.45)` / `rgba(28,36,48,.25)` | `rgba(0,0,0,.6)` / `rgba(0,0,0,.5)` | Dialog backdrop and shadow |

Third-party marks (the Google "G") keep their own colours in both themes.

### Type
System stack: `Inter, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`. Amounts use `font-variant-numeric:
tabular-nums` and are right-aligned.
Scale: 32/40 bold (headline totals), 24/32 semibold (page title), 18/26 semibold (section), 15/22 regular (body),
13/18 (labels, table meta).

### Spacing and shape
4px base; common steps 8, 12, 16, 24, 32. Cards: 12px radius, 1px `line` border, no heavy shadows. Buttons: 40px
tall, 8px radius. Dialogs: 16px radius, 480px wide, `backdrop` token behind them.

### Components
- **Sidebar**: 232px, logo at top, nav items with icon + label, account email and "Sign out" at the bottom.
- **Buttons**: primary (accent-fill, on-accent text), secondary (surface, ink text, btn-line border), danger
  (danger-fill, on-accent text), text button (amber-strong text).
- **Status chips**: dot + word, never colour alone: Reconciled (ok), Needs password (warn), Reading… (neutral),
  Didn't add up (danger), Bank not supported yet (neutral).
- **Amount**: currency code before the number (`AED 1,284.50`). Refunds and credits show a leading minus and ok colour
  with the word "Refund" in the row.
- **Not verified label**: every alert transaction carries the muted line "from alert email, not verified" under the
  merchant name (12/16, ink-muted). Summary panels use a neutral chip "From alert emails, not verified". Statement
  reconciliation applies to statements only; alert transactions are never shown as reconciled.
- **Limit progress**: an 8px bar on `amber-track`. Fill is `amber` below 80%, `warn` from 80% (with the chip
  "Near limit · 86%"), `danger` and full when over (with the chip "Over by AED 412.00"). The chip word is the signal;
  the colour only repeats it. No limit: no bar, the muted words "No limit". The bar is `aria-hidden`.
- **Category button**: a small pill (surface, `line` border, category name and a chevron) in transaction rows; its
  accessible name is "Category: Groceries. Change category". Opens the change-category dialog.
- **Amount field**: currency code inside the field on the left in `ink-muted`, the number right-aligned and tabular.
- **Currency switch**: a two-button group (AED | INR) with `aria-pressed`, selected button in amber-tint / amber-ink.
  Shown only when the user has more than one currency.

### Tone of voice
Ferret is introduced as "your personal finance manager"; spending is its first part, so copy about spending stays on
the Spending page and doesn't describe the whole product.
Plain, calm, a little warm. Say what happened and what to do next. No blame ("That password didn't open the file",
not "Invalid password"). No finance jargon beyond what is printed on a statement.

### Logo
The mark is a flat, single-colour ferret silhouette drawn as one bold stroke: its sleek body is a check mark, and
a pointed head with one small ear leads the way up and forward. There is no face (no eye, mask or muzzle), so it
stays clean and modern at every size. It says both halves of the product: Ferret goes through your statements, and
every one is checked so the numbers add up. At 16px it reads as an amber tick with a pointed tip; larger, the head
and ear read as a ferret. It is amber only, which reads on both the light and the dark `paper`, so the mark is the
same in both themes. Keep the check shape, the pointed head and the ear if it is redrawn; don't add facial details.
The wordmark is lowercase "ferret", semibold with tight letter-spacing.
- `brand/mark.svg`: app icon, favicon, sidebar on narrow screens. Minimum 16px.
- `brand/logo.svg`: mark plus the lowercase wordmark "ferret" in ink. On dark backgrounds the wordmark switches
  to `paper` (`#FAF7F2`); the mark stays as is. In the app the wordmark is HTML text in the `ink` token, so it
  follows the theme on its own. The mark is the same in both themes.
- Clear space around the logo: at least half the mark's height. Don't recolour the ferret, rotate it, or put it on amber.

## Accessibility
- WCAG 2.2 AA contrast in both themes. Amber is never used for text or as the only signal.
- Focus ring, chips and error text are checked in both themes; status chips keep their dot and word in dark.
- Every status uses a word as well as a colour.
- Full keyboard use: skip link to main content; visible 3px amber-strong focus ring; dialogs trap focus, close on Esc,
  return focus to the control that opened them.
- Password fields have a show/hide toggle with an accessible label; errors are tied to fields with
  `aria-describedby` and announced with `role="alert"`.
- Charts have a text equivalent (the top-merchant list is a list with numbers, not just bars).
- Processing progress uses `aria-live="polite"`.

## Open questions
- Sign-in method: designed as "Continue with Google" plus an emailed sign-in link (no Ferret password to store or
  leak). Google sign-in is separate from connecting Gmail; using the same account is convenient but not required.
- Multiple currencies: S02 shows one currency at a time with a switch and never adds them together. Limits are set
  per currency on S06 and never converted.
- The built-in merchant rules will miss local merchants at first; the change-category dialog is the fix, and the
  rules list grows with the readers.
- Which Indian banks' alert emails are read first; S02's first-run copy says "credit cards from Indian banks" until then.
- S03, S04 and S05 need a follow-up for alert-only sources: S03 loses the upload drop zone and statement history
  (it could become the Gmail and alert-sources page), S04 has no use without statements, and S05 loses saved
  statement passwords.
