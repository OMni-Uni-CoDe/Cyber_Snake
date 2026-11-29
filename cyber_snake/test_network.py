"""Validation tests for the Cyber Snake network generator."""

import sys
from collections import deque

sys.path.insert(0, r"games\cyber_snake")

from systems.network import Network


SEEDS = [1, 42, 12345, 99999]


def get_reachable_positions(network, respect_firewalls=False):
    """Return all positions reachable from the network start."""

    start = network.start_position

    queue = deque([start])
    visited = {start}

    while queue:

        current = queue.popleft()

        for neighbor in network.neighbors(current):

            if neighbor in visited:
                continue

            if respect_firewalls:
                node = network.get_node(neighbor)

                if node is None:
                    continue

                if node.blocks_movement:
                    continue

            visited.add(neighbor)
            queue.append(neighbor)

    return visited


def network_signature(network):
    """Return a deterministic representation of a network."""

    node_signature = tuple(
        (
            node.position,
            node.node_type.value,
        )
        for node in network.nodes
    )

    connection_signature = tuple(
        sorted(network.connections)
    )

    return (
        node_signature,
        connection_signature,
        network.start_position,
        network.target_position,
        network.extraction_position,
    )


def test_objective_reachability():
    """Both objectives must be reachable through traversable nodes."""

    for seed in SEEDS:

        network = Network().generate(seed)

        reachable = get_reachable_positions(
            network,
            respect_firewalls=True,
        )

        assert network.target_position in reachable, (
            f"Seed {seed}: server is not traversable"
        )

        assert network.extraction_position in reachable, (
            f"Seed {seed}: extraction is not traversable"
        )


def test_graph_connectivity():
    """Every generated node must belong to the network graph."""

    for seed in SEEDS:

        network = Network().generate(seed)

        reachable = get_reachable_positions(network)

        assert len(reachable) == len(network.nodes), (
            f"Seed {seed}: network contains disconnected nodes"
        )


def test_unique_positions():
    """No two network nodes may occupy the same grid position."""

    for seed in SEEDS:

        network = Network().generate(seed)

        positions = [
            node.position
            for node in network.nodes
        ]

        assert len(positions) == len(set(positions)), (
            f"Seed {seed}: duplicate node position detected"
        )


def test_valid_connections():
    """Every connection must reference real network nodes."""

    for seed in SEEDS:

        network = Network().generate(seed)

        node_positions = {
            node.position
            for node in network.nodes
        }

        for first, second in network.connections:

            assert first in node_positions, (
                f"Seed {seed}: invalid connection endpoint {first}"
            )

            assert second in node_positions, (
                f"Seed {seed}: invalid connection endpoint {second}"
            )

            assert first != second, (
                f"Seed {seed}: self-connection detected"
            )


def test_seed_determinism():
    """The same seed must always generate the same network."""

    for seed in SEEDS:

        first = Network().generate(seed)
        second = Network().generate(seed)

        assert network_signature(first) == network_signature(second), (
            f"Seed {seed}: generation is not deterministic"
        )


def test_seed_variation():
    """Different seeds should be capable of producing different networks."""

    signatures = {
        network_signature(
            Network().generate(seed)
        )
        for seed in SEEDS
    }

    assert len(signatures) > 1, (
        "All tested seeds produced identical networks"
    )


def run_tests():
    """Run all network validation tests."""

    tests = [
        (
            "Objective reachability",
            test_objective_reachability,
        ),
        (
            "Graph connectivity",
            test_graph_connectivity,
        ),
        (
            "Unique positions",
            test_unique_positions,
        ),
        (
            "Valid connections",
            test_valid_connections,
        ),
        (
            "Seed determinism",
            test_seed_determinism,
        ),
        (
            "Seed variation",
            test_seed_variation,
        ),
        (
            "Initial route traversal",
            test_initial_route_is_traversable,
        ),
        
    ]

    print("CYBER SNAKE NETWORK VALIDATION")
    print("=" * 60)

    all_passed = True

    for name, test in tests:

        try:
            test()
            print(f"PASS  {name}")

        except AssertionError as error:
            all_passed = False
            print(f"FAIL  {name}")
            print(f"      {error}")

    print("=" * 60)

    if all_passed:
        print("RESULT: ALL NETWORK TESTS PASSED")
        return 0

    print("RESULT: NETWORK TESTS FAILED")
    return 1

def test_initial_route_is_traversable():
    """Verify the initial route contains valid traversable connections."""

    for seed in SEEDS:
        network = Network()
        network.generate(seed=seed)

        route = network.initial_route(3)

        assert route
        assert route[0] == network.start_position
        assert len(route) == 3

        for position in route:
            node = network.get_node(position)

            assert node is not None
            assert not node.blocks_movement

        for current_position, next_position in zip(
            route,
            route[1:],
        ):
            assert (
                next_position
                in network.neighbors(current_position)
            )

if __name__ == "__main__":
    raise SystemExit(run_tests())