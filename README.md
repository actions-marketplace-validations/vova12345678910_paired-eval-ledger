# Paired Eval Ledger

**Catch a regression hidden by a better average.** Pair scored JSONL by ID. Compare mean loss, p95 latency and total cost overall and by slice.

[Try the free browser checker](https://developer-release-checks.peakedart9.chatgpt.site/#eval) · [Run the CLI](#run-locally) · [Use the GitHub Action](#github-action)

[![License: MIT](https://img.shields.io/badge/license-MIT-12654c.svg)](https://github.com/vova12345678910/paired-eval-ledger/blob/main/LICENSE)
[![Verify release fixtures](https://github.com/vova12345678910/paired-eval-ledger/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/vova12345678910/paired-eval-ledger/actions/workflows/verify.yml?query=branch%3Amain)

## Run locally

The CLI and Action are free under MIT. Use Python 3.9+ with no additional packages. The example deliberately exits 1. Your files stay on the machine running the check.

```bash
git clone --depth 1 https://github.com/vova12345678910/paired-eval-ledger.git
cd paired-eval-ledger
python3 check.py examples/baseline.jsonl examples/candidate.jsonl --max-slice-drop 0.05
```

```text
Overall: 2 paired cases; mean score drop -0.050000; limit 0.000000.
  p95 ms 400.00 -> 710.00 (+310.00) | total USD 0.010000 -> 0.011000 (+0.001000)
Slice 'billing': 1 paired cases; mean score drop 0.200000; limit 0.050000. FAIL
  p95 ms 400.00 -> 710.00 (+310.00) | total USD 0.006000 -> 0.007000 (+0.001000)
Slice 'search': 1 paired cases; mean score drop -0.300000; limit 0.050000.
  p95 ms 120.00 -> 130.00 (+10.00) | total USD 0.004000 -> 0.004000 (+0.000000)
```

The overall score rises by 0.05, but billing loses 0.20. With a 0.05 slice limit the check fails. Restore the billing score to 1 to see it pass.

## Input and limits

Use one object per line with a unique string `id` and a numeric `score` from 0 to 1. Optional fields are `slice`, `latency_ms` and `cost_usd`. Missing slices become `unassigned`. Case IDs and slice membership must match.

The overall loss limit defaults to 0. Pass `--max-score-drop` to change it. Slices are informational until you set `--max-slice-drop`. Each limit is an absolute score drop. p95 uses nearest rank. If a metric is missing on either side of a group, that comparison shows n/a. One case illustrates the arithmetic only. Use consistent graders and representative samples. No model calls. Limit 32 MiB per file.

## GitHub Action

Replace the failing example paths with your own checked-in files. This example follows main. Pin a reviewed commit SHA for reproducible runs.

```yaml
name: Paired Eval Ledger
on: [pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: vova12345678910/paired-eval-ledger@main
        with:
          baseline: examples/baseline.jsonl
          candidate: examples/candidate.jsonl
          max-slice-drop: "0.05"
```

Exit 0 means the check passed. Exit 1 flags a finding. Exit 2 indicates an input or configuration error. Run the regression tests with `python3 -m unittest discover -s tests -v`.

## Optional Studio edition

Apply different limits by cohort, gate latency and cost, and share HTML, JSON and JUnit reports. [View a sample report](https://developer-release-checks.peakedart9.chatgpt.site/samples/eval-example.html).

<!-- studio-checkout -->
[**Paired Eval Ledger Studio · $19 one-time download · USDT BEP20**](https://developer-qa-checkout-counts.peakedart9.chatgpt.site/buy/paired-eval)
<!-- /studio-checkout -->
