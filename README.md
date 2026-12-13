# Paired Eval Ledger

<!-- studio-checkout -->
[![Buy Studio Edition ($29) — Instant Download](https://img.shields.io/badge/Buy%20Studio%20Edition%20%C2%B7%20%2429-Instant%20Download-086149?style=for-the-badge)](https://app.lava.top/products/34a253a7-e8b2-4b4d-b0fa-f1638fa376d7)

**Paired Eval Ledger Studio** · Before rollout, catch cost and p95 latency regressions hidden by a better average score. [Try the free browser checker](https://developer-release-checks.peakedart9.chatgpt.site/#eval)
<!-- /studio-checkout -->

[![License: MIT](https://img.shields.io/badge/license-MIT-12654c.svg)](https://github.com/vova12345678910/paired-eval-ledger/blob/main/LICENSE)
Free checker and CLI under MIT. Paid downloads are licensed separately.

Catch missing test cases before a higher mean score wins. The free Action checks case IDs and mean loss on scored JSONL without calling a model.


**Paid edition** — Set cohort limits, compare p95 latency and cost, and export JUnit, JSON and HTML.

```text
Before  [exit 1]  Case coverage changed: 1 missing and 0 added.
After   [exit 0]  2 paired cases; mean score drop 0.000000; limit 0.020000.
```

Restore the missing search case in the candidate run.

**Median 27.64 ms · p95 33.66 ms** · First output line shown for each run. 40 local processes on macOS ARM64, Python 3.11.0, corrected fixture, one warm-up. Includes process startup. Nearest-rank p95 is the 38th sorted duration. These timings describe this small check only.

[![Verify release fixtures](https://github.com/vova12345678910/paired-eval-ledger/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/vova12345678910/paired-eval-ledger/actions/workflows/verify.yml?query=branch%3Amain)

## Reproduce the result

Run in a fresh clone using Bash. The example creates or replaces the named fixture files. The first check intentionally exits 1.

```bash
printf '%s' '{"id":"billing","score":1}
{"id":"search","score":0.8}
' > baseline.jsonl
printf '%s' '{"id":"billing","score":1}
' > candidate.jsonl
GITHUB_WORKSPACE="$PWD" PEL_BASE=baseline.jsonl PEL_HEAD=candidate.jsonl PEL_DROP=0.02 python3 check.py
printf '%s' '{"id":"billing","score":1}
{"id":"search","score":0.8}
' > candidate.jsonl
GITHUB_WORKSPACE="$PWD" PEL_BASE=baseline.jsonl PEL_HEAD=candidate.jsonl PEL_DROP=0.02 python3 check.py
```

## Run the free check in CI

Save as `.github/workflows/release-check.yml`. Commit your input files or adjust the paths to your own checked-out data.

```yaml
name: Release check
on: [pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: vova12345678910/paired-eval-ledger@9f82403f60abc346897c9c6721ddbbbae4fc7938
        with:
          baseline: 'baseline.jsonl'
          candidate: 'candidate.jsonl'
          max-score-drop: '0.02'
```

## What the paid report adds

In the separate three-case Studio fixture, the mean improves from 0.867 to 0.883. Billing p95 goes from 400 to 710 ms (+77.5%), above the 20% limit. Billing cost goes from $0.006 to $0.007 (+16.7%) while the total stays at $0.010. Two billing cases illustrate the calculation only.

**Illustrative cost calculation** — If you avoid replaying 1,000 already-scored cases at $0.003 each, that saves $3 per comparison. New model outputs still require grading.

## File format and limitations

Changing a prompt, a model or a retrieval step can change both the score and the evaluation set. This Action first checks that the same case IDs appear exactly once on each side, then compares their mean scores. Inputs stay on your runner. Provide a UTF-8 JSON object per line with a stable string `id` and a numeric `score` from 0 to 1.

```json
{"id":"support-040","score":0.95}
{"id":"support-041","score":0.80}
```

Try the [interactive three-case comparison](https://developer-release-checks.peakedart9.chatgpt.site/#eval).

Generate both files first. The runner needs Python 3.9+ and Bash.

Exit 0 passes, 1 flags a regression or cohort change, and 2 indicates invalid data or configuration. The threshold is an absolute score difference. Use consistent graders and case IDs. This tool consumes previously scored experiments and never calls a model. A pass on a small fixture does not establish production performance.

[View the HTML report produced by the paid example](https://developer-release-checks.peakedart9.chatgpt.site/samples/eval-example.html).

**Included sample guarantee.** With Python 3.9 or later, the Studio fixture reports a 0.25 score loss on billing-01 and billing p95 latency rising from 400 to 710 ms. Both billing gates fail and the CLI writes HTML, JSON and JUnit reports.

[Paired Eval Ledger Studio](https://app.lava.top/products/34a253a7-e8b2-4b4d-b0fa-f1638fa376d7) adds slice-specific thresholds, cost and tail-latency comparisons, per-case deltas, standalone HTML, JSON and JUnit reports. $29 perpetual internal license for one organization. For a worked example, run the two rows above unchanged and then lower the second candidate score to 0.70. Under a 0.02 limit, the first comparison passes and the second flags a 0.05 mean score loss.
