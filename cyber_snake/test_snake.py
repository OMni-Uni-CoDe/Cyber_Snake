"""Tests for the Cyber Snake data-chain entity."""

import sys
import unittest

sys.path.insert(0, r"games\cyber_snake")

from entities.snake import DataChain


class DataChainTest(unittest.TestCase):
    """Verify core data-chain behavior."""

    def test_reset_accepts_network_positions(self):
        """The chain should accept explicit network positions."""

        positions = [
            (4, 10),
            (3, 10),
            (2, 10),
        ]

        chain = DataChain(positions)

        self.assertEqual(chain.segments, positions)
        self.assertEqual(chain.head, (4, 10))
        self.assertEqual(chain.length, 3)

    def test_move_to_adds_new_head(self):
        """Moving to a network position should add it as the head."""

        chain = DataChain(
            [
                (4, 10),
                (3, 10),
            ]
        )

        new_position = (5, 10)

        result = chain.move_to(new_position)

        self.assertEqual(result, new_position)
        self.assertEqual(
            chain.head,
            new_position,
        )
        self.assertEqual(
            chain.segments,
            [
                (5, 10),
                (4, 10),
                (3, 10),
            ],
        )

    def test_remove_tail_preserves_minimum_length(self):
        """Removing the tail should never reduce the chain below one segment."""

        chain = DataChain([(1, 1)])

        removed = chain.remove_tail()

        self.assertIsNone(removed)
        self.assertEqual(chain.length, 1)

    def test_shrink_preserves_minimum_length(self):
        """Shrinking should never remove the final segment."""

        chain = DataChain(
            [
                (3, 3),
                (2, 3),
                (1, 3),
            ]
        )

        removed = chain.shrink(10)

        self.assertEqual(removed, 2)
        self.assertEqual(chain.length, 1)

    def test_self_collision_detection(self):
        """The chain should detect when its head overlaps its body."""

        chain = DataChain(
            [
                (3, 3),
                (2, 3),
                (3, 3),
            ]
        )

        self.assertTrue(chain.collides_with_self())


if __name__ == "__main__":
    unittest.main()