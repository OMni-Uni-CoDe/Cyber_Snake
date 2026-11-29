"""Tests for the Cyber Snake network traversal system."""

import sys
import unittest

sys.path.insert(0, r"games\cyber_snake")

from entities.nodes import NetworkNode, NodeType
from systems.movement import MovementResult, NetworkTraversal
from systems.network import Network


class NetworkTraversalTest(unittest.TestCase):
    """Verify movement rules on a deterministic test network."""

    def setUp(self):
        """Create a small predictable network for each test."""

        self.network = Network()

        start = NetworkNode(
            node_type=NodeType.ROUTER,
            position=(0, 0),
        )

        router = NetworkNode(
            node_type=NodeType.ROUTER,
            position=(1, 0),
        )

        server = NetworkNode(
            node_type=NodeType.SERVER,
            position=(2, 0),
        )

        firewall = NetworkNode(
            node_type=NodeType.FIREWALL,
            position=(1, 1),
        )

        isolated = NetworkNode(
            node_type=NodeType.ROUTER,
            position=(5, 5),
        )

        self.network.nodes = [
            start,
            router,
            server,
            firewall,
            isolated,
        ]

        self.network.connections = {
            ((0, 0), (1, 0)),
            ((1, 0), (2, 0)),
            ((1, 0), (1, 1)),
        }

        self.traversal = NetworkTraversal(
            self.network
        )

    def test_connected_node_can_be_reached(self):
        """A directly connected traversable node should allow movement."""

        result = self.traversal.move(
            (0, 0),
            (1, 0),
        )

        self.assertEqual(
            result,
            MovementResult.MOVED,
        )

    def test_disconnected_node_is_blocked(self):
        """A valid node without a direct connection should be blocked."""

        result = self.traversal.move(
            (0, 0),
            (2, 0),
        )

        self.assertEqual(
            result,
            MovementResult.BLOCKED,
        )

    def test_firewall_node_is_blocked(self):
        """Firewall nodes should prevent traversal."""

        result = self.traversal.move(
            (1, 0),
            (1, 1),
        )

        self.assertEqual(
            result,
            MovementResult.BLOCKED,
        )

    def test_invalid_current_position_is_rejected(self):
        """Movement from a position outside the network should be invalid."""

        result = self.traversal.move(
            (99, 99),
            (1, 0),
        )

        self.assertEqual(
            result,
            MovementResult.INVALID,
        )

    def test_invalid_destination_is_rejected(self):
        """Movement to a position outside the network should be invalid."""

        result = self.traversal.move(
            (0, 0),
            (99, 99),
        )

        self.assertEqual(
            result,
            MovementResult.INVALID,
        )

    def test_neighbors_exclude_firewalls(self):
        """Traversable neighbors should exclude blocked nodes."""

        neighbors = self.traversal.neighbors(
            (1, 0)
        )

        positions = {
            node.position
            for node in neighbors
        }

        self.assertEqual(
            positions,
            {(0, 0), (2, 0)},
        )

    def test_direction_selects_matching_neighbor(self):
        """Directional input should select the matching connected node."""

        node = self.traversal.choose_neighbor(
            (1, 0),
            (1, 0),
        )

        self.assertIsNotNone(node)

        self.assertEqual(
            node.position,
            (2, 0),
        )

    def test_direction_does_not_select_firewall(self):
        """Directional selection should ignore blocked nodes."""

        node = self.traversal.choose_neighbor(
            (1, 0),
            (0, 1),
        )

        self.assertIsNone(node)


if __name__ == "__main__":
    unittest.main()