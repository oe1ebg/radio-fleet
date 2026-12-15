## Decision: use the CSV output of memory-channels-processor

The program asks memory-channels-processor (MCP) for CSV output and not for JSON.

Reason: in memory-channels-processor 0.2.5 (the pinned version), the JSON output fails with the installed pandas. The CSV output works and has the source columns, which the snapshot keeps.

Revisit this when a later MCP release fixes its JSON output. The snapshot format does not depend on it.
