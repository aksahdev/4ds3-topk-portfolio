"""Top-K shopper analytics.

Given customers with an average spend (in integer cents), select the K customers
with the largest average spend and attach the most expensive product each
bought.  Two exact strategies are provided:

* top_k_heap  -- one pass with a bounded min-heap: O(N log K) time, O(K) space.
* top_k_merge -- full merge sort followed by a K-element slice: O(N log N).

Ties in average spend are broken by ascending customer id, so the output is
deterministic and a customer's position never depends on input order.

Run the demo:
    python3 topk.py --customers 100000 --k 1000
"""

from __future__ import annotations

import argparse
import random
import time
from dataclasses import dataclass
from heapq import heappop, heappush, heapreplace
from typing import Iterable, List


@dataclass(frozen=True, slots=True)
class Customer:
    """One row of the already-aggregated customer report input.

    avg_spend_cents is the customer's average spend, stored in integer cents to
    avoid floating-point rounding.  top_product is the product with the highest
    unit price in that customer's purchase history; it is materialised when the
    input snapshot is built so that this selection pass does not rescan millions
    of individual order lines.
    """

    customer_id: int
    avg_spend_cents: int
    top_product: str


def _validate_k(k: int) -> None:
    if not isinstance(k, int):
        raise TypeError("k must be an integer")
    if k < 0:
        raise ValueError("k must be non-negative")


def top_k_heap(customers: Iterable[Customer], k: int) -> List[Customer]:
    """Return the K best customers, best first, using a bounded min-heap.

    The heap keeps the K best records seen so far.  Its root is the weakest
    record currently kept, so a new record can be rejected with one O(1)
    comparison.  A record that beats the root replaces it in O(log K).

    Heap entries are (avg_spend_cents, -customer_id, top_product).  The negative
    id makes the smaller customer id rank better without a custom comparator.
    """
    _validate_k(k)
    if k == 0:
        return []

    heap: list[tuple[int, int, str]] = []
    for customer in customers:
        item = (
            customer.avg_spend_cents,
            -customer.customer_id,
            customer.top_product,
        )
        if len(heap) < k:
            heappush(heap, item)
        elif item > heap[0]:
            # The new record outranks the weakest record currently selected.
            heapreplace(heap, item)

    # Popping a min-heap gives weakest first; reverse to return best first.
    selected: List[Customer] = []
    while heap:
        avg_spend, negative_id, product = heappop(heap)
        selected.append(Customer(-negative_id, avg_spend, product))
    selected.reverse()
    return selected


def _outranks(left: Customer, right: Customer) -> bool:
    """True when left must appear before right in the final report."""
    if left.avg_spend_cents != right.avg_spend_cents:
        return left.avg_spend_cents > right.avg_spend_cents
    return left.customer_id < right.customer_id


def _merge(left: List[Customer], right: List[Customer]) -> List[Customer]:
    merged: List[Customer] = []
    i = j = 0
    while i < len(left) and j < len(right):
        # Taking left on a tie preserves the left-to-right stability of the
        # sort; the explicit customer-id rule still makes the report total.
        if _outranks(right[j], left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def _merge_sort(customers: List[Customer]) -> List[Customer]:
    if len(customers) <= 1:
        return customers[:]
    middle = len(customers) // 2
    left = _merge_sort(customers[:middle])
    right = _merge_sort(customers[middle:])
    return _merge(left, right)


def top_k_merge(customers: Iterable[Customer], k: int) -> List[Customer]:
    """Return the K best customers using a full merge sort, then a slice.

    This is the straightforward full-ordering solution.  It is O(N log N) and
    needs O(N) working memory, but it also handles the case where the business
    needs every customer in sorted order, not just the first K.
    """
    _validate_k(k)
    if k == 0:
        return []
    return _merge_sort(list(customers))[:k]


def make_customers(count: int, seed: int = 42) -> List[Customer]:
    """Build a reproducible synthetic dataset for the demo and benchmarks."""
    if count < 0:
        raise ValueError("count must be non-negative")
    rng = random.Random(seed)
    product_names = [f"SKU-{number:04d}" for number in range(1, 201)]
    return [
        Customer(
            customer_id=customer_id,
            avg_spend_cents=rng.randint(500, 50_000),
            top_product=rng.choice(product_names),
        )
        for customer_id in range(1, count + 1)
    ]


def _run_demo(count: int, k: int, seed: int) -> None:
    customers = make_customers(count, seed)

    started = time.perf_counter()
    heap_result = top_k_heap(customers, k)
    heap_ms = (time.perf_counter() - started) * 1_000

    started = time.perf_counter()
    merge_result = top_k_merge(customers, k)
    merge_ms = (time.perf_counter() - started) * 1_000

    if [(c.customer_id, c.avg_spend_cents) for c in heap_result] != [
        (c.customer_id, c.avg_spend_cents) for c in merge_result
    ]:
        raise AssertionError("the two methods disagreed")

    print(f"{count:,} customers, K={k:,}, seed={seed}")
    print(f"bounded heap : {heap_ms:9.2f} ms")
    print(f"merge sort   : {merge_ms:9.2f} ms")
    print("\nTop 10 rows:")
    print(f"{'rank':>4}  {'customer':>8}  {'avg spend':>10}  product")
    for rank, customer in enumerate(heap_result[:10], start=1):
        print(
            f"{rank:>4}  {customer.customer_id:>8}  "
            f"{customer.avg_spend_cents / 100:>10,.2f}  {customer.top_product}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customers", type=int, default=100_000)
    parser.add_argument("--k", type=int, default=1_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    _run_demo(args.customers, args.k, args.seed)


if __name__ == "__main__":
    main()
