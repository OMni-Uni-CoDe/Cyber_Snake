"""Procedural network generation for Cyber Snake."""

from dataclasses import dataclass, field
import random

import pygame

import settings
from entities.nodes import NetworkNode, NodeType


@dataclass
class Network:
    """A connected network graph containing interactive nodes."""

    nodes: list[NetworkNode] = field(default_factory=list)

    connections: set[
        tuple[tuple[int, int], tuple[int, int]]
    ] = field(default_factory=set)

    start_position: tuple[int, int] | None = None
    target_position: tuple[int, int] | None = None
    extraction_position: tuple[int, int] | None = None

    @property
    def grid_columns(self):
        """Return the width of the playable grid."""

        return settings.GRID_COLUMNS

    @property
    def grid_rows(self):
        """Return the height of the playable grid."""

        return settings.GRID_ROWS


    def reset(self):
        """Remove the current network."""

        self.nodes.clear()
        self.connections.clear()

        self.start_position = None
        self.target_position = None
        self.extraction_position = None

    def generate(self, seed=None):
        """Generate a connected network with reachable objectives."""

        self.reset()

        rng = random.Random(seed)

        columns = 9
        rows_per_column = 3

        column_spacing = max(
            3,
            settings.GRID_COLUMNS // (columns + 1),
        )

        center_row = settings.GRID_ROWS // 2

        layers = []

        # ------------------------------------------------------------
        # Create network layers
        # ------------------------------------------------------------

        for column in range(columns):

            grid_x = (column + 1) * column_spacing

            row_positions = self._generate_row_positions(
                column,
                columns,
                center_row,
                rows_per_column,
                rng,
            )

            layer = []

            for grid_y in row_positions:

                position = (grid_x, grid_y)

                node_type = self._choose_node_type(
                    column,
                    columns,
                    grid_y,
                    center_row,
                    rng,
                )

                node = NetworkNode(
                    node_type=node_type,
                    position=position,
                )

                self.nodes.append(node)
                layer.append(node)

            layers.append(layer)

        # ------------------------------------------------------------
        # Identify important endpoints
        # ------------------------------------------------------------

        self.start_position = layers[0][0].position

        server_node = min(
            layers[-1],
            key=lambda node: abs(
                node.position[1] - (center_row - 3)
            ),
        )

        extraction_candidates = [
            node
            for node in layers[-1]
            if node is not server_node
        ]

        extraction_node = min(
            extraction_candidates,
            key=lambda node: abs(
                node.position[1] - (center_row + 3)
            ),
        )

        server_node.node_type = NodeType.SERVER
        extraction_node.node_type = NodeType.EXTRACTION

        self.target_position = server_node.position
        self.extraction_position = extraction_node.position

        # ------------------------------------------------------------
        # Build guaranteed traversable routes
        # ------------------------------------------------------------

        self._connect_guaranteed_routes(
            layers,
            server_node,
            extraction_node,
            rng,
        )

        # ------------------------------------------------------------
        # Make every network node part of the graph
        # ------------------------------------------------------------

        self._connect_all_nodes(
            layers,
        )

        # ------------------------------------------------------------
        # Add optional alternate routes
        # ------------------------------------------------------------

        self._add_optional_connections(
            layers,
            rng,
        )

        return self

    def _generate_row_positions(
        self,
        column,
        total_columns,
        center_row,
        rows_per_column,
        rng,
    ):
        """Generate grid rows for one network layer."""

        if column == 0:
            return [center_row]

        if column == total_columns - 1:
            return [
                center_row - 3,
                center_row + 3,
            ]

        possible_rows = list(
            range(
                max(3, center_row - 8),
                min(
                    settings.GRID_ROWS - 3,
                    center_row + 9,
                ),
                3,
            )
        )

        count = rng.randint(
            2,
            rows_per_column,
        )

        return sorted(
            rng.sample(
                possible_rows,
                min(
                    count,
                    len(possible_rows),
                ),
            )
        )

    def _choose_node_type(
        self,
        column,
        total_columns,
        grid_y,
        center_row,
        rng,
    ):
        """Choose a node type based on its network position."""

        if column == 0:
            return NodeType.ROUTER

        if column == total_columns - 1:

            if grid_y < center_row:
                return NodeType.SERVER

            return NodeType.EXTRACTION

        roll = rng.random()

        if roll < 0.48:
            return NodeType.ROUTER

        if roll < 0.68:
            return NodeType.FIREWALL

        if roll < 0.82:
            return NodeType.HONEYPOT

        if roll < 0.94:
            return NodeType.INFECTED

        return NodeType.ROUTER

    def _connect_guaranteed_routes(
        self,
        layers,
        server_node,
        extraction_node,
        rng,
    ):
        """Create guaranteed traversable routes to both objectives."""

        intermediate_layers = layers[1:-1]

        server_route = []
        extraction_route = []

        # ------------------------------------------------------------
        # Reserve two different traversable nodes in each layer.
        # ------------------------------------------------------------

        for layer in intermediate_layers:

            if len(layer) >= 2:

                selected = rng.sample(
                    layer,
                    2,
                )

                server_node_for_layer = selected[0]
                extraction_node_for_layer = selected[1]

            else:
                server_node_for_layer = layer[0]
                extraction_node_for_layer = layer[0]

            # Guaranteed routes must never depend on a firewall.
            server_node_for_layer.node_type = NodeType.ROUTER
            extraction_node_for_layer.node_type = NodeType.ROUTER

            server_route.append(
                server_node_for_layer
            )

            extraction_route.append(
                extraction_node_for_layer
            )

        # ------------------------------------------------------------
        # Start -> Server
        # ------------------------------------------------------------

        current_node = layers[0][0]

        for next_node in server_route:

            self.connect(
                current_node.position,
                next_node.position,
            )

            current_node = next_node

        self.connect(
            current_node.position,
            server_node.position,
        )

        # ------------------------------------------------------------
        # Start -> Extraction
        # ------------------------------------------------------------

        current_node = layers[0][0]

        for next_node in extraction_route:

            self.connect(
                current_node.position,
                next_node.position,
            )

            current_node = next_node

        self.connect(
            current_node.position,
            extraction_node.position,
        )

    def _connect_all_nodes(
        self,
        layers,
    ):
        """Ensure every generated node belongs to the network graph."""

        for current_layer, next_layer in zip(
            layers,
            layers[1:],
        ):

            for next_node in next_layer:

                nearest = min(
                    current_layer,
                    key=lambda node: self._distance(
                        node.position,
                        next_node.position,
                    ),
                )

                self.connect(
                    nearest.position,
                    next_node.position,
                )

    def _add_optional_connections(
        self,
        layers,
        rng,
    ):
        """Add alternate routes without removing guaranteed paths."""

        for current_layer, next_layer in zip(
            layers,
            layers[1:],
        ):

            for current_node in current_layer:

                if rng.random() >= 0.45:
                    continue

                candidate = min(
                    next_layer,
                    key=lambda node: (
                        self._distance(
                            current_node.position,
                            node.position,
                        )
                        + rng.random() * 4
                    ),
                )

                self.connect(
                    current_node.position,
                    candidate.position,
                )

    def connect(
        self,
        first,
        second,
    ):
        """Create an undirected connection between two nodes."""

        if first == second:
            return

        connection = tuple(
            sorted(
                (first, second),
                key=lambda position: (
                    position[0],
                    position[1],
                ),
            )
        )

        self.connections.add(connection)

    def get_node(
        self,
        position,
    ):
        """Return the node at a grid position."""

        for node in self.nodes:

            if node.position == position:
                return node

        return None

    def initial_route(self, length=3):
        """Return the first positions on a traversable route."""

        if length < 1:
            return []

        if self.start_position is None:
            return []

        if self.target_position is None:
            return [self.start_position]

        queue = [
            [self.start_position]
        ]

        visited = {
            self.start_position
        }

        while queue:

            path = queue.pop(0)
            current_position = path[-1]

            if current_position == self.target_position:
                return path[:length]

            neighbors = sorted(
                self.neighbors(current_position),
                key=lambda position: (
                    position[0],
                    position[1],
                ),
            )

            for position in neighbors:

                if position in visited:
                    continue

                node = self.get_node(position)

                if node is None:
                    continue

                if node.blocks_movement:
                    continue

                visited.add(position)

                queue.append(
                    path + [position]
                )

        return [self.start_position]
    def neighbors(
        self,
        position,
    ):
        """Return positions directly connected to a node."""

        result = []

        for first, second in self.connections:

            if first == position:
                result.append(second)

            elif second == position:
                result.append(first)

        return result

    @staticmethod
    def _distance(
        first,
        second,
    ):
        """Return Manhattan distance between two grid positions."""

        return (
            abs(first[0] - second[0])
            + abs(first[1] - second[1])
        )

    def draw(
        self,
        surface,
    ):
        """Draw network connections and nodes."""

        # Draw connections first so nodes appear underneath nothing.
        for first, second in self.connections:

            first_pixel = (
                first[0] * settings.CELL_SIZE
                + settings.CELL_SIZE // 2,
                first[1] * settings.CELL_SIZE
                + settings.CELL_SIZE // 2,
            )

            second_pixel = (
                second[0] * settings.CELL_SIZE
                + settings.CELL_SIZE // 2,
                second[1] * settings.CELL_SIZE
                + settings.CELL_SIZE // 2,
            )

            pygame.draw.line(
                surface,
                settings.GRID,
                first_pixel,
                second_pixel,
                2,
            )

        # Draw nodes on top of connections.
        for node in self.nodes:
            node.draw(surface)