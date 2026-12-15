## Decision: power is a level, with radio-specific names in the profile

A channel, an override, a template entry and the profile ask for a power as a level (Max, High, Mid, Low, Min) or as watts. The profile maps each level to the value of the radio.

Reason: the same list must work on radios with different power steps. Names that belong to one radio, such as a turbo level, stay in its profile, mapped to a level, so that no list has to know the radio.

Watts go to the nearest level, a tie to the lower value, and a result that differs from the request is reported.
