# Tidyline · CSV review workbench

A supplier sends a catalog with duplicate SKUs, missing vendors and inconsistent formatting. Which rows can go into the inventory system today? Tidyline separates ready records from exceptions and gives a reviewer the original and proposed values for every change.

**[Try the live demo ↗](https://drkmtr1.github.io/tidyline-csv/)**  ·  [View source](index.html)  ·  [Inspect tests](test.py)

[![Tidyline showing the proposed edits for a supplier catalog](preview.webp)](https://drkmtr1.github.io/tidyline-csv/)

**Run it** — Download the project and open `index.html` in a modern browser. No build, sign-in, server or network connection is required. The default catalog contains 36 synthetic records. This is an AI-assisted portfolio demonstration.

## Try a review

1. Open **Review 6 formatting fixes**. Compare the proposed spacing and email-domain changes and approve them together. Ready rows go from 22 to 28, with eight exceptions left. One **Undo** reverses the entire batch.
2. Inspect row 03 and follow the link to row 09. Two products share SKU `004829`. Neither can enter the ready file until you correct the conflict or hold one of the rows. Return a held record to review to recheck the match.
3. Choose **Edit row** on row 04. Add the missing supplier, save the draft, then approve it. If a later edit introduces a key collision with an approved row, both records return to review. Undo restores the whole prior state.
4. Open **Export**. The ready file includes every ready row, regardless of search or page. The review log includes each original record, proposed fields, current flags and decision. Check that ready, held and review counts sum to the source count.
5. Choose **Save session (.json)**. Reload and choose **Resume session** below the table. Your data, settings, saved edits, decisions, filter, search and position return together.

## How batch approval works

The batch preview covers all matching pages. It includes only untouched rows with formatting as their sole issue. It checks ordinary spacing in known descriptive columns such as product name and supplier, plus domain case in email columns. Review the listed differences before accepting. Even whitespace can carry meaning.

A changed key, missing field, formula-like text, multiline value, conflicting record or hand edit disqualifies the row. Changes to unknown column types stay in manual review. If no rows qualify, the batch action stays hidden.

## Import your own file

Use a comma-delimited UTF-8 CSV with a header and at least one data row. Quoted commas, doubled quotes and embedded line breaks are supported. Limits are 2 MiB, 5,000 data rows and 40 columns. Duplicate or blank header names, mismatched row widths and malformed quoting reject the whole import. The current review remains intact on rejection.

```csv
SKU,Product name,Supplier,Email
0012," Maple  board ",Fieldworks,orders@FIELD.EXAMPLE
0012,"Tea jar, large",Mira,orders@mira.example
0013,Linen napkin,,orders@mira.example
```

## Decisions and limits

- The browser keeps each review in memory. Export before leaving. Switching records discards unsaved editor text. Reset clears decisions and edits. Reapplying rules starts a fresh review of the original data.
- **Session files contain unencrypted original records, current values and search text.** Store them privately. Only resume files you trust. Version 1 JSON files up to 32 MiB are checked for structure, row widths, decisions, conflicts and an accidental-change checksum before replacing your review. The checksum cannot verify authorship. Undo history and unsaved typing are excluded.
- The default proposal trims outer whitespace, collapses repeated ordinary spaces and lowercases email-like domains. Disable these under **Cleanup rules** when spacing is meaningful. Basic email checks are heuristic. No addresses are verified remotely.
- Matching uses case-sensitive values as exported, including formula protection. A header named SKU, ID, order ID or product ID enables key checks. Choose a different key or full-row matching under **Cleanup rules**. Held rows are excluded from matching and the ready file. Blank keys and active collisions block approval. Correcting a conflict clears the warning, but a revoked approval still needs fresh review. Other flags can be approved individually.
- CSV output quotes every cell. Formula-like values, including signed numeric strings, receive a leading apostrophe as a precaution for spreadsheet imports. This can change literal values, including in the log. Keep the source file. Import as text for leading zeros and review untrusted data before opening it in a spreadsheet.
- The table prioritizes the first three columns and shows fewer on narrow screens. The detail view includes every field. Rows are numbered by data record, excluding the header.

## Reproduce the browser checks

With Python 3 and Playwright available, run these commands from this directory.

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set `CHROMIUM_PATH` to use an installed Chromium executable instead. The browser suite checks batch approval and undo, key conflicts introduced after approval, duplicate navigation, protected export values, quoted input, markup escaping and five viewport widths. It also exercises a 5,000-row import, rejects a 5,001st row, restores saved settings and page position, and rejects six invalid session variants without replacing the open review. The app itself has no runtime dependencies.
