# Top-K Shopper Analytics — 4DS3 Final Portfolio

[![tests](https://github.com/aksahdev/4ds3-topk-portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/aksahdev/4ds3-topk-portfolio/actions/workflows/tests.yml)

Selecting the **1,000 highest-spending customers** from a large online-store
dataset, together with the **most expensive product** each selected customer
bought. The project compares two exact approaches:

| Approach | Time | Extra space | Output |
|---|---:|---:|---|
| Insertion sort + slice | O(N²) | O(1) | Fully sorted |
| Full merge sort + slice | O(N log N) | O(N) | Fully sorted |
| **Bounded min-heap** | **O(N log K)** | **O(K)** | Top K only, best first |

The bounded heap is the design used for the top-K report. It keeps the K best
records seen so far, with the weakest selected record at the root. A new record
that does not beat the root is rejected in O(1); otherwise it replaces the root
in O(log K).

This repository accompanies the 3-page final portfolio PDF:
[`docs/4DS3_Final_Portfolio_Abhinav_Sahdev.pdf`](docs/4DS3_Final_Portfolio_Abhinav_Sahdev.pdf).

Course: 4DS3 Data Structures and Algorithms, Fall 2026  
Portfolio problem: Assignment 2, Optional Question 1

## Quick start

Python 3.10+ is required. The selection code and tests use only the standard
library.

```bash
# inspect a demo run
python3 topk.py --customers 100000 --k 1000

# run the test suite
python3 -m unittest discover -s tests -v

# reproduce the benchmark (standard library only)
python3 benchmark.py --repeats 3

# optional: rebuild the chart from results/benchmark.csv
python3 make_chart.py
```

`make_chart.py` needs `matplotlib`; the core implementation and benchmark do not.

## Input assumptions

Each customer row contains three fields:

- `customer_id` — unique, positive integer.
- `avg_spend_cents` — average amount spent, stored as integer cents. Integer
  arithmetic avoids binary floating-point tie and rounding surprises.
- `top_product` — the most expensive product (highest unit price) in that
  customer's purchase history, materialised when the reporting snapshot is
  built.

The selection pass assumes these rows come from one consistent snapshot. It is
an append-only batch pass: a late change to a record is handled by rebuilding
from the next snapshot, not by editing an already processed heap entry.

Ties in average spend are broken by **ascending customer id**, so the top-K list
is deterministic and independent of input order.

## Why a heap?

For a report that needs only the first K records, sorting all N records computes
far more order than is needed. The heap maintains exactly one piece of order:
its root is the weakest record among the K currently selected. That lets each
new record be screened with one comparison, and only a record that belongs in
the top K pays O(log K) to enter. With K = 1,000, log₂K ≈ 10, while sorting all
N records has to do Θ(N log N) comparisons.

Merge sort is the better choice when the business needs the **complete** sorted
list, such as a report that ranks every customer or needs multiple stable sort
keys. Insertion sort is only appropriate for small or almost-sorted batches.

## Files

| Path | Purpose |
|---|---|
| `topk.py` | Customer record, bounded-heap selection, pure-Python merge sort, demo CLI |
| `tests/test_topk.py` | Edge cases, tie-breaking, randomized equivalence to a reference sort |
| `benchmark.py` | Timings for random heap input, worst-case ascending heap input, and merge sort |
| `results/benchmark.csv` | Raw benchmark output used by the portfolio |
| `make_chart.py` | Rebuilds `docs/runtime.svg` and `results/runtime.png` from the CSV |
| `docs/portfolio.html` | Source for the portfolio PDF |
| `docs/4DS3_Final_Portfolio_Abhinav_Sahdev.pdf` | Final 3-page portfolio |

## Benchmark notes

Measured with Python 3.14.4 on an Intel Core i7-9750H, K = 1,000, median of
three timed repeats after one warm-up. Synthetic average spends are uniform in
[500, 50,000] cents.

![Runtime scaling chart](results/runtime.png)

The heap path uses Python's C-accelerated `heapq` module. The merge-sort path is
a clear, course-style pure-Python implementation. Absolute times therefore
include an implementation-language constant; the asymptotic argument and the
scaling trend are the main points.

| N | Heap, random | Heap, ascending (worst case) | Merge sort |
|---:|---:|---:|---:|
| 50,000 | 8.24 ms | 26.26 ms | 137.35 ms |
| 100,000 | 12.99 ms | 53.33 ms | 304.75 ms |
| 200,000 | 23.75 ms | 118.16 ms | 679.73 ms |
| 400,000 | 44.97 ms | 240.25 ms | 1,534.13 ms |

## Limitations and next steps

- The result is exact, but it is only as fresh as the input snapshot.
- If records are edited or deleted continuously and the top-K list must update
  immediately, a batch heap is not enough. One option is an order-statistic
  red-black tree (a red-black tree augmented with subtree sizes) supporting
  rank selection, insert, and delete in O(log N). That adds substantial
  implementation and concurrency complexity, so it is not justified for a daily
  report.
- The report keeps only IDs, aggregates, and product codes; access control and
  audit logging are still required in a real deployment.
