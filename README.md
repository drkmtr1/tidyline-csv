# Tidyline · CSV review workbench

A supplier sends a catalog with duplicate SKUs, missing vendors and inconsistent formatting. Which rows can go into the inventory system today? Tidyline separates ready records from exceptions and gives a reviewer the original and proposed values for every change.

**[Try the live demo ↗](https://drkmtr1.github.io/tidyline-csv/)**  ·  [View source](index.html)  ·  [Inspect tests](test.py)

[![Tidyline showing the proposed edits for a supplier catalog](preview.webp)](https://drkmtr1.github.io/tidyline-csv/)

**Run it** — Download the project and open `index.html` in a modern browser. No build, sign-in, server or network connection is required. The default catalog contains 36 synthetic records. This is an AI-assisted portfolio demonstration.

## Try a review

1. Start with 22 ready records and 14 awaiting review. Row 01 shows whitespace fixes and a lowercased email domain. Approve it to move the ready count to 23.
2. Inspect row 03 and follow its link to row 09. The same SKU identifies two different products. Hold one row, edit the other, or leave both for review. Tidyline never deletes a match automatically.
3. Try **Edit row** on row 04 to add the missing supplier. Save the draft, then approve it. Use **Undo** to step back through decisions.
4. Open **Export**. The ready file includes all automatically clean and explicitly approved rows, independent of search or page. The review log includes every record, original fields, proposed fields, current flags and the latest decision. This makes the original row count easy to reconcile.

## Import your own file

Use a comma-delimited UTF-8 CSV with a header and at least one data row. Quoted commas, doubled quotes and embedded line breaks are supported. Limits are 2 MiB, 5,000 data rows and 40 columns. Duplicate or blank header names, mismatched row widths and malformed quoting reject the whole import. The current review remains intact on rejection.

```csv
SKU,Product name,Supplier,Email
0012," Maple  board ",Fieldworks,orders@FIELD.EXAMPLE
0012,"Tea jar, large",Mira,orders@mira.example
0013,Linen napkin,,orders@mira.example
```

## Decisions and limits

- The browser stores the review in memory. Export before leaving. Switching records discards unsaved editor text. Reset discards decisions and edits. Reapplying rules starts a fresh review of the original data.
- The default proposal trims outer whitespace, collapses repeated ordinary spaces and lowercases email-like domains. Disable these under **Cleanup rules** when spacing is meaningful. Basic email checks are heuristic. No addresses are verified remotely.
- Matching is case sensitive on proposed values. A header named SKU, ID, order ID or product ID enables key checks. Choose another key or full-row matching under **Cleanup rules**. Held records still participate in comparisons. Explicit approvals override flags, including subsequent conflicts. Recheck the review log before using the results.
- CSV output quotes every cell. Formula-like values, including signed numeric strings, receive a leading apostrophe as a precaution for spreadsheet imports. This can change literal values, including in the log. Keep the source file. Import as text for leading zeros and review untrusted data before opening it in a spreadsheet.
- The table prioritizes the first three columns and shows fewer on narrow screens. The detail view includes every field. Rows are numbered by data record, excluding the header.

## Reproduce the browser checks

With Python 3 and Playwright available, run these commands from this directory.

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set `CHROMIUM_PATH` to use an installed Chromium executable instead. Tests cover proposed changes, review and undo, duplicate navigation, settings, quoted input, export values, malformed input, markup escaping and viewport widths. The app itself has no runtime dependencies.
