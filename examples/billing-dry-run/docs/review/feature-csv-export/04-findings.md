# Findings

intent:   deletes PricingServiceTest.emptyInvoiceIsRejected, unrelated to FIN-12
findings: issue blocking · InvoiceCsvExporter.java:19 · customer name written raw · a name like "Smith, Jones" shifts every later column for finance · quote fields per RFC 4180 (wrap in quotes, double inner quotes)
          issue blocking · InvoiceCsvExporter.java:23 · IOException swallowed · finance gets a silently truncated file and no error · let it propagate (UncheckedIOException) or declare it
          issue blocking · PricingServiceTest.java (deleted test) · empty-invoice rejection loses its only test · restore the test
          suggestion non-blocking · InvoiceCsvExporterTest.java:12 · only the header is asserted · add a test with two invoices, one with a comma in the name
tests:    InvoiceCsvExporter.java:20 — drop the row loop entirely — survives: only the header is asserted
rules:    none (no CODING_STANDARDS.md)
known:    none
praise:   InvoiceCsvExporter.java:17 — explicit header row makes the import self-describing
