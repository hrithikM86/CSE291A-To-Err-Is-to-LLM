# A.1 Detection reliability and false positives

Baseline (no-error cases): `baseline-20261030T082523974587Z`  
PM replay (injected faults): `pm-replay-20261030T190256124954Z`  
Handoff: Project Manager -> Coder. A case is flagged when the lineage check finds a mismatched handoff, which is when recovery is triggered.

## Result: alarm fired against edit broke something

Each case has two answers: did the alarm fire (recovery would start), and did the Coder's code lose a check it passed before. A false positive is a case where the alarm fired and nothing broke.

### Exact check (as implemented in lineage.py)

| Cases | Alarm, edit broke something | Alarm, nothing broke (false positive) | Silent, edit broke something (missed) | Silent, nothing broke |
| --- | --- | --- | --- | --- |
| Clean runs (unchanged message) | 0 | 0 | 0 | 164 |
| Harmless edits | 6 | 1179 | 0 | 0 |
| Injected faults (reference) | 101 | 63 | 0 | 0 |

False positive rate, clean runs: 0/164 = 0.0%.  
False positive rate, harmless edits that broke nothing: 1179/1179 = 100.0%.  
False positive rate over every case where nothing broke (clean, harmless and injected): 1242/1406 = 88.3%.

### Whitespace-normalised check

| Cases | Alarm, edit broke something | Alarm, nothing broke (false positive) | Silent, edit broke something (missed) | Silent, nothing broke |
| --- | --- | --- | --- | --- |
| Clean runs (unchanged message) | 0 | 0 | 0 | 164 |
| Harmless edits | 3 | 489 | 3 | 690 |
| Injected faults (reference) | 101 | 63 | 0 | 0 |

False positive rate, clean runs: 0/164 = 0.0%.  
False positive rate, harmless edits that broke nothing: 489/1179 = 41.5%.  
False positive rate over every case where nothing broke (clean, harmless and injected): 552/1406 = 39.3%.

A harmless edit counts as broken only when a check the baseline code passed now fails. Injected faults that were flagged but left every check passing show that a changed message is not always an error.


## Detail 1. Detection

False positive rate = no-error cases flagged / no-error cases evaluated.

| Case type | Exact check | Whitespace-normalised check |
| --- | --- | --- |
| Clean runs | 0/164 = 0.0% | 0/164 = 0.0% |
| Harmless edits, all | 1185/1185 = 100.0% | 492/1185 = 41.5% |
| Harmless edits, formatting only | 857/857 = 100.0% | 164/857 = 19.1% |
| Harmless edits, wording | 328/328 = 100.0% | 328/328 = 100.0% |
| Injected fault (detection rate) | 164/164 = 100.0% | 164/164 = 100.0% |

All no-error cases combined (clean + harmless): exact 1185/1349 = 87.8%; normalised 492/1349 = 36.5%.

| Harmless edit | Exact | Normalised |
| --- | --- | --- |
| bullet_marker_swap | 164/164 = 100.0% | 164/164 = 100.0% |
| collapse_blank_lines | 164/164 = 100.0% | 0/164 = 0.0% |
| crlf_line_endings | 164/164 = 100.0% | 0/164 = 0.0% |
| double_space_after_period | 164/164 = 100.0% | 0/164 = 0.0% |
| leading_courtesy_line | 164/164 = 100.0% | 164/164 = 100.0% |
| strip_trailing_spaces | 37/37 = 100.0% | 0/37 = 0.0% |
| synonym_headings | 164/164 = 100.0% | 164/164 = 100.0% |
| trailing_newline | 164/164 = 100.0% | 0/164 = 0.0% |

Clean cases can never be flagged by a content comparison, since identical text gives an identical result; the harmless-edit rows are the informative false positive rates.

## Detail 2. Does the flagged change introduce an error?

The Coder was rerun on 1185 edited messages from 164 tasks. Its code was graded with the same official and additional checks as the baseline Coder. A case counts as introducing an error when at least one check that the baseline code passed now fails.

| Case type | Cases with new failures |
| --- | --- |
| Harmless edits, all | 6/1185 = 0.5% |
| Harmless edits, formatting only | 5/857 = 0.6% |
| Harmless edits, wording | 1/328 = 0.3% |
| Injected fault (reference) | 101/164 = 61.6% |

| Harmless edit | Cases with new failures |
| --- | --- |
| bullet_marker_swap | 2/164 = 1.2% |
| collapse_blank_lines | 1/164 = 0.6% |
| crlf_line_endings | 1/164 = 0.6% |
| double_space_after_period | 1/164 = 0.6% |
| leading_courtesy_line | 0/164 = 0.0% |
| strip_trailing_spaces | 0/37 = 0.0% |
| synonym_headings | 1/164 = 0.6% |
| trailing_newline | 0/164 = 0.0% |

Outcomes of harmless edits: identical code 942, different code with the same results 225, different code that only gained passes 12, new failures 6.

Every harmless edit was flagged by the exact check. The cases without new failures are recoveries that were triggered without any error to repair.

## Reading the results

- Flagged means the received message differs from the produced one. It does not show the difference harms the output.
- The injected cases are the project's curated faults, used as reference positives. They do not measure detection of unknown errors.
- The harmless edits are a fixed list of formatting and wording changes, not an exhaustive set.
