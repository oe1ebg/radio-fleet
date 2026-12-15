## Decision: generated objects carry the `gen_` id prefix

Every generated contact, group list, channel, zone and scan list has an id that starts with `gen_`.

Reason: a rebuild must replace exactly the generated objects and leave the hand-made ones, the settings, the radio IDs and the positioning settings of the base alone. The prefix is the only mark that tells them apart without a second file.

Consequence: a hand-made object must not use an id that starts with `gen_`.
