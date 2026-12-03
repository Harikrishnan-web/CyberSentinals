# Test scenarios and answer key

Recorded outcomes from the project verification suite.

| Scenario | Expected | Observed | Passed |
|---|---|---|---|
| Normal burst of 20 successes | 0 | 0 | True |
| Single failed login | 0 | 0 | True |
| Five failures within two minutes | 1 | 1 | True |
| Five failures spaced three minutes apart | 0 | 0 | True |
| Duplicate records | 0 | 0 | True |
| Four failures at threshold boundary | 0 | 0 | True |
| Out-of-order delivery | 1 | 1 | True |
| Adversarial noise mixed with valid records | [1, 2] | [1, 2] | True |
| Reset context changes review priority | ['student-b:High', 'student-a:Medium'] | ['student-b:High', 'student-a:Medium'] | True |
| Possible technique in offline draft | True | True | True |
| No repeated feature vectors across split | 0 | 0 | True |
| New attack family excluded from training | 0 | 0 | True |
| Majority detected on portsweep | True | True | True |
| Majority detected on neptune | True | True | True |
| Dashboard renders | 0 | 0 | True |
| Export requires review | True | True | True |
| Reviewed report available | False | False | True |
| Network evidence available | True | True | True |
| Live CPU model drafts using current evidence | True | True | True |
| TCP pending threshold 3 | [] | [] | True |
| TCP pending threshold 8 | ['Medium'] | ['Medium'] | True |
| TCP pending threshold 20 | ['High'] | ['High'] | True |
| Loopback excluded | 0 | 0 | True |
| Device mode starts paused | False | False | True |
| Pinned device finding retains original evidence | At test UTC, PID 123 had 20 TCP entries across 1 remote addresses and 20 remote ports, with 20 in SYN_SENT. | At test UTC, PID 123 had 20 TCP entries across 1 remote addresses and 20 remote ports, with 20 in SYN_SENT. | True |
| Device report presents structured verification plan | True | True | True |
| Local model writes detailed device assessment | True | True | True |
| Device report export enabled after review | False | False | True |
