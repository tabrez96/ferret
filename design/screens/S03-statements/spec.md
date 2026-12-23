---
id: S03
name: Statements
purpose: Bring statements in (Gmail or PDF) and see whether each one added up
size: 1280x800
---

## Content and actions
- Gmail strip: connection status, account, last checked, "Check now". When not connected: "Connect Gmail" (Google
  consent, read-only), returning here.
- Upload drop zone: drag a PDF or "Choose PDF" (a real button opening the file picker; accepts .pdf, max 10 MB,
  several files at once). Trust line: "Ferret reads the file, checks the totals, then deletes it."
- History table, newest first: statement month, card, source and date, status chip, amount spent, action.
  - Reconciled (ok): numbers saved and shown on S02.
  - Needs password (warn): "Enter password" opens S04. Happens for a new card or when a saved password stops working.
    The file waits, encrypted, for at most 7 days from when it arrived. Under the chip the row says
    "Waiting until <date>" (e.g. "Waiting until 7 Nov"). If the password is entered, parsing continues. If the user
    picks "Skip this statement" on S04, or 7 days pass, the file is deleted and the row says
    "Skipped: upload or re-fetch from Gmail to try again". Closing S04 with Esc leaves the row as it is.
  - Didn't add up (danger): row expands to show opening balance, transactions read, closing balance and the
    difference, the message that nothing was saved and the file is deleted, "Upload again" and "Report problem"
    (sends bank, month and totals only).
  - Bank not supported yet (neutral).
- Duplicate upload of an already reconciled statement: info toast "You already have this statement. Nothing changed."

## States
- Main (`screen.html`): Gmail connected, one statement needing a password, one that didn't add up (expanded).
- Processing (`states/processing.html`): progress card replacing the drop zone: Opened, Read N transactions,
  Checking the totals add up, Deleting the file. `aria-live="polite"`.
- Empty (`states/empty.html`): Gmail not connected, drop zone, "No statements yet".
- Unsupported bank (`states/unsupported-bank.html`): danger notice naming the detected bank and the supported list;
  file deleted, nothing saved.
- Not a statement / unreadable PDF: same notice pattern: "This doesn't look like a credit card statement."
- Gmail disconnected by Google (token expired): warn strip "Gmail stopped connecting. Reconnect to keep statements
  coming in." with "Reconnect".
- Dark theme: `states/dark.html` shows the main state with the dark tokens. The app follows the system setting; every state above has a dark version through the same tokens.

## Notes and open questions
- "Didn't add up" is the plain-language name for a failed reconciliation check, used everywhere.
- Report problem never sends the file or any transaction text.
- A locked statement never waits longer than 7 days, so no statement file stays on the server indefinitely. The
  deadline is shown on the row so the deletion is never a surprise.

## Change log
- First version.
- Added the dark theme (follows the system setting) and moved all colours to theme tokens; replaced the older ferret drawing in the page with the approved mark. Asked for in design review.
- Sidebar and header mark replaced with the redrawn logo (ferret leaping as a check mark), after the original logo was sent back for something stronger.
- Logo redrawn as a flat ferret silhouette without face details, for a more modern look; sidebar and header mark updated in every state (requested in design review).
- Locked statements now wait at most 7 days, with "Waiting until <date>" under the Needs password chip; the skip action is renamed "Skip this statement" (raised in architecture review).
- Sidebar gained Categories (S06) (ticket T-330).
