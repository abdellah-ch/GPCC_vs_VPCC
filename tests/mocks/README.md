# Test doubles (NOT codecs, NOT measurements)

| File | Imitates | Purpose |
|---|---|---|
| `mock_tmc3.py` | `tmc3` CLI and log lines; decoded PLY in G,B,R order | exercise the G-PCC adapter, log parsing and probes |
| `mock_tmc2.py` | `PccAppEncoder` / `PccAppDecoder` (by program name) | exercise the V-PCC adapter (staging, %04d patterns, cfg order) |
| `mock_pcerror.py` | `pc_error` output format | test the parser only (values come from ecopcc itself, so agreement is circular) |
| `fake_rapl.py` | `/sys/class/powercap` tree, power = idle + k x busy cores | test sampling, wrap-around and stage integration |
| `setup_selftest.py` | builds a mock environment + `selftest.yaml` | used by `scripts/selftest.sh` and the test suite |

Every result produced with these files is marked `synthetic: true` and the report says so in its first line.
