"""Property and edge-case tests for the top-K selection methods."""

from __future__ import annotations

import random
import unittest

from topk import Customer, make_customers, top_k_heap, top_k_merge


def reference(customers, k):
    return sorted(
        customers, key=lambda c: (-c.avg_spend_cents, c.customer_id)
    )[:k]


class TopKTests(unittest.TestCase):
    def test_known_example(self):
        customers = [
            Customer(1, 2_000, "A"),
            Customer(2, 5_000, "B"),
            Customer(3, 3_000, "C"),
            Customer(4, 5_000, "D"),
            Customer(5, 1_000, "E"),
        ]
        expected = [customers[1], customers[3], customers[2]]
        self.assertEqual(top_k_heap(customers, 3), expected)
        self.assertEqual(top_k_merge(customers, 3), expected)

    def test_ties_go_to_smaller_customer_id(self):
        customers = [
            Customer(9, 4_000, "A"),
            Customer(2, 4_000, "B"),
            Customer(5, 4_000, "C"),
        ]
        self.assertEqual(
            [c.customer_id for c in top_k_heap(customers, 2)], [2, 5]
        )

    def test_k_equals_zero(self):
        self.assertEqual(top_k_heap(make_customers(10), 0), [])
        self.assertEqual(top_k_merge(make_customers(10), 0), [])

    def test_k_larger_than_dataset(self):
        customers = make_customers(7)
        self.assertEqual(top_k_heap(customers, 50), reference(customers, 50))
        self.assertEqual(top_k_merge(customers, 50), reference(customers, 50))

    def test_empty_input(self):
        self.assertEqual(top_k_heap([], 5), [])
        self.assertEqual(top_k_merge([], 5), [])

    def test_negative_k_is_rejected(self):
        with self.assertRaises(ValueError):
            top_k_heap([], -1)
        with self.assertRaises(ValueError):
            top_k_merge([], -1)

    def test_k_is_an_integer(self):
        with self.assertRaises(TypeError):
            top_k_heap([], 2.5)

    def test_randomized_equivalence_to_reference(self):
        rng = random.Random(20241217)
        for trial in range(1_500):
            n = rng.randint(0, 80)
            k = rng.randint(0, 90)
            customer_ids = rng.sample(range(1, 1_000), n)
            customers = [
                Customer(
                    customer_id=customer_id,
                    avg_spend_cents=rng.choice([0, 100, 100, 250, 999, 10_000]),
                    top_product=f"P{rng.randint(1, 8)}",
                )
                for customer_id in customer_ids
            ]
            expected = reference(customers, k)
            self.assertEqual(top_k_heap(customers, k), expected)
            self.assertEqual(top_k_merge(customers, k), expected)

    def test_heap_is_order_independent_under_ties(self):
        customers = [
            Customer(i, 1_000 + (i % 3), f"P{i % 4}") for i in range(1, 60)
        ]
        expected = reference(customers, 12)
        shuffled = customers[:]
        random.Random(7).shuffle(shuffled)
        self.assertEqual(top_k_heap(shuffled, 12), expected)


if __name__ == "__main__":
    unittest.main()
