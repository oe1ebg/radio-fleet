## Decision: channel names are unique per mode

When two channels of one mode get the same name, the second ends in ` 2`, the third in ` 3`, cut to the name length. A new contact's name is cut to the name length, and ends in its number when it was cut and another contact has the cut name.

Reason: the Hytera tool finds a record by its name. Two records with one name would let an edit change the wrong one. The two DMR repeaters of one callsign are the common case.

## Decision: the tool is configured, not built in

The command lines of the Hytera tool are in `tools.hytera` of the data-root `fleet.yaml`.

Reason: the tool is the owner's private CLI. This repository is public and does not name it or its scripts. A later Hytera tool can replace the command lines without a change to the model or the profiles, as long as it uses the same files (see the conflicts in the baseline change).
