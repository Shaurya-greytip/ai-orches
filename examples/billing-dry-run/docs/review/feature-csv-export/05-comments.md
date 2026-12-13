# Review: feature/csv-export — CSV export of invoices (FIN-12)

Proposed verdict: request changes — three blocking issues
Reviewer's verdict: request changes

## Summary comment
Adds a CSV export of all invoices for finance. The header row is a good choice. Three things block it: customer names are not quoted, so a comma in a name breaks the file; write errors are swallowed, so finance could import a truncated file without knowing; and the empty-invoice test in PricingServiceTest is deleted, which looks unrelated to this change.

## Inline comments
| # | File:line | Label | Blocking | Comment |
| --- | --- | --- | --- | --- |
| 1 | src/main/java/com/acme/billing/InvoiceCsvExporter.java:19 | issue | yes | issue (blocking): the customer name goes in unquoted, so "Smith, Jones" shifts every later column. Quote fields per RFC 4180. |
| 2 | src/main/java/com/acme/billing/InvoiceCsvExporter.java:23 | issue | yes | issue (blocking): this swallows the IOException, so a failed write produces a short file with no error. Could it propagate as UncheckedIOException? |
| 3 | src/test/java/com/acme/billing/PricingServiceTest.java | issue | yes | issue (blocking): this removes emptyInvoiceIsRejected, the only test for the empty-items check. Was that intended? |
| 4 | src/test/java/com/acme/billing/InvoiceCsvExporterTest.java:12 | suggestion | no | suggestion (non-blocking): a test with two invoices, one with a comma in the name, would pin the row format. |
