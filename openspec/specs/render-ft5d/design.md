## Decision: write the CSV through the output format of MCP

The program does not write the ADMS-14 CSV itself. It gives the channels to the `yaesu-ft5d` output of memory-channels-processor, with the banks as bank filters.

Reason: the format belongs to MCP, which already writes a CSV that its own format accepts. A second writer here would have to follow every change of the format.

Consequence: what the output cannot carry (for example DCS) fails the build, because the program cannot change what MCP writes.
