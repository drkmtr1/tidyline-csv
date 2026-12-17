# Tidyline · CSV review workbench

Two products share one SKU. Which one belongs in the inventory system, and what happens to the other one?

**[Try the live demo](https://drkmtr1.github.io/tidyline-csv/)** · **[See the sample quality report](https://drkmtr1.github.io/tidyline-csv/example.html)** · [Source](index.html) · [Tests](test.py)

Select **Key clashes** to find conflicting records. Open **Compare all 2 rows**. Keep one and hold the other, then undo the decision to verify both records are still there.

The sample starts with 22 ready rows. Reviewing six formatting fixes and resolving one SKU conflict leaves 29 ready, six unresolved and one held. All 36 records are accounted for.

*AI-assisted portfolio demo using synthetic data. Files are processed in your browser.*

[![Tidyline showing the proposed edits for a supplier catalog](preview.webp)](https://drkmtr1.github.io/tidyline-csv/)

**Run it** — Download the project and open `index.html` in a modern browser. No build, sign-in, server or network connection is required. The default catalog contains 36 synthetic records.

## Try a review

1. Open **Review 6 formatting fixes**. Compare the proposed spacing and email-domain changes and approve them together. Ready rows go from 22 to 28, with eight exceptions left. One **Undo** reverses the entire batch.
2. Inspect row 03 and follow the link to row 09. Two products share SKU `004829`. Neither can enter the ready file until you correct the conflict or hold one of the rows. Return a held record to review to recheck the match.
3. Choose **Edit row** on row 04. Add the missing supplier, save the draft, then approve it. If a later edit introduces a key collision with an approved row, both records return to review. Undo restores the whole prior state.
4. Open **Export**. The ready file includes every ready row, regardless of search or page. The review log includes each original record, proposed fields, current flags and decision. Check that ready, held and review counts sum to the source count.
5. Choose **Save session (.json)**. Reload and choose **Resume session** below the table. Your data, settings, saved edits, decisions, filter, search and position return together.

## Find the rows that need attention

**Review by issue** groups every awaiting record once. The sample starts with two rows in a key clash, two identical rows, four records with missing values and six formatting proposals. Select a category, then search within it. **All records** clears both filters. Queue counts always cover the entire file. The row detail lists additional flags.

Priority runs from key clashes and duplicate rows through formula risks, missing fields, email checks, manual edits and formatting. Changes recalculate the groups. Held and approved rows leave the queue. Undo and session restore retain the chosen issue.

## Compare duplicates side by side

Open **Key clashes**, search for **Canvas**, and choose **Compare all 2 rows**. You can see both rows even though the search returned only one. Check highlighted differences and other flags. Struck-through values show the original before edits. Select a keeper and confirm to hold all other members. The review log retains all records. An edited keeper or a keeper with remaining flags stays in review.

Groups larger than four records have navigation controls. Compare all pages before confirming. Cancel closes the comparison unchanged. **Undo** restores the entire group and your previous search in a single action.

## Hand off a reconciliation report

Choose **Export → Download quality report (.html)**, open the file locally and use the browser print command to print it or save a PDF. It contains no scripts or external assets. It reports the entire file under the current rules, irrespective of your search or page. The first pass applies the same rules to the original values without saved edits or approvals. Current totals reflect saved decisions.\n\nAfter batch approving the six formatting fixes and keeping row 03 in the SKU conflict, the example has **29 ready, 6 in review and 1 held** out of 36. The report breaks down queue movement, lists every pending and held record by row number and explains which rules were active. A reduction in open issues can include holds and approvals. It does not certify that every source error was corrected.\n\nThe report includes the filename, generation time, aggregate counts, row numbers and flag labels. It omits field contents. Check the filename before sharing. Keep the CSV review log and session JSON private when they contain sensitive data.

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
