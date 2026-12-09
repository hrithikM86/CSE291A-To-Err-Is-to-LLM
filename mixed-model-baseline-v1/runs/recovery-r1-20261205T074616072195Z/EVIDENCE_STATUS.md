# Evidence completeness

This is a four-task generation archive, not verified evaluation evidence.
The historical `study.json` marks tasks as evaluated and `summary.csv` contains
reported pass/fail values, but the original `evaluation.json` files were not
included in the contribution. Those scores cannot be independently checked here.

The Coder and final source files have been reconstructed from each saved trace's
`delivered_output`, after verifying its recorded output hash, using the runner's
code-fence removal convention. This restores generated artifacts, not missing
grading results. No models or Docker checks were run for this reconstruction.

Keep the original trace, study and summary records unchanged. Obtain the original
evaluation files from the author, or perform a separately labelled fresh Docker
evaluation before using this archive as correctness evidence. The main midterm
tables continue to use the complete `recovery_m5_*` studies instead.
