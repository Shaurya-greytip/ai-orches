# Recon

change: adds InvoiceCsvExporter.export(Writer) writing id,customer,issued,due,total per invoice; deletes one PricingService test.
vs intent: differs — the deleted test is unrelated to export.
untested: rows (only the header is asserted); names containing commas or quotes; IOException path.
deleted: emptyInvoiceIsRejected — covered the empty-items IllegalArgumentException (PricingService.java:16).
Relevant learnings: none for export.
