"""Free grid movement system for Cyber Snake."""

from systems.network import Network


class GridMovement:
    """Controls free movement across the game grid."""

    DIRECTIONS = {
        "UP": (0, -1),
        "DOWN": (0, 1),
        "LEFT": (-1, 0),
        "RIGHT": (1, 0),
    }

    def __init__(self, network: Network):
        self.network = network

    def destination(self, current_position, direction):
        """Return the next grid position if movement is possible."""

        if current_position is None:
            return None

        if direction is None:
            return None

        dx, dy = direction

        if (dx, dy) not in self.DIRECTIONS.values():
            return None

        current_x, current_y = current_position

        destination = (
            current_x + dx,
            current_y + dy,
        )

        destination_x, destination_y = destination

        if not (
            0 <= destination_x < self.network.grid_columns
            and 0 <= destination_y < self.network.grid_rows
        ):
            return None

        node = self.network.get_node(destination)

        if node is not None and node.blocks_movement:
            return None

        return destination