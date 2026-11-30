# Sample output: SYNTHETIC self-test (NOT results)

Produced by `scripts/selftest.sh`-style run: 2 synthetic sequences x 2 frames, MOCK G-PCC/V-PCC codecs
(tests/mocks), SIMULATED energy counter (power = 4 W + 12 W x busy cores), 3 repetitions, differential
(geometry-only) runs enabled, 288 chains, 0 failures. Paths in config_used.yaml point to the temporary
folder used for the run.

It shows the format of everything a real campaign produces: report.md, tables/*.csv (long, wide, per-frame,
per-sequence, stage summary, estimates, BD, preference), figures/, raw/*.jsonl, and the logs + probe files
of two example chains. The numbers say nothing about G-PCC or V-PCC.
