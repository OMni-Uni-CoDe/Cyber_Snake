"""Network traversal system for Cyber Snake."""

from systems.network import Network


class MovementResult:
    """Possible results of a traversal request."""

    MOVED = "MOVED"
    BLOCKED = "BLOCKED"
    INVALID = "INVALID"


class NetworkTraversal:
    """Controls movement between connected network nodes."""

    def __init__(self, network: Network):
        self.network = network

    def can_move(self, current_position, destination_position):
        """Return whether two positions are directly connected."""

        if current_position is None:
            return False

        if destination_position is None:
            return False

        return destination_position in self.network.neighbors(
            current_position
        )

    def move(
        self,
        current_position,
        destination_position,
    ):
        """Attempt to move from one network node to another."""

        if current_position is None:
            return MovementResult.INVALID

        if destination_position is None:
            return MovementResult.INVALID

        if self.network.get_node(
            current_position
        ) is None:
            return MovementResult.INVALID

        destination = self.network.get_node(
            destination_position
        )

        if destination is None:
            return MovementResult.INVALID

        if destination.blocks_movement:
            return MovementResult.BLOCKED

        if not self.can_move(
            current_position,
            destination_position,
        ):
            return MovementResult.BLOCKED

        return MovementResult.MOVED

    def neighbors(self, position):
        """Return traversable neighboring nodes."""

        result = []

        for neighbor_position in self.network.neighbors(
            position
        ):
            node = self.network.get_node(
                neighbor_position
            )

            if node is None:
                continue

            if node.blocks_movement:
                continue

            result.append(node)

        return result

    def choose_neighbor(
        self,
        current_position,
        direction,
    ):
        """Choose a connected node matching a direction."""

        neighbors = self.neighbors(
            current_position
        )

        if not neighbors:
            return None

        dx, dy = direction

        best_node = None
        best_score = None

        current_x, current_y = current_position

        for node in neighbors:

            node_x, node_y = node.position

            offset_x = node_x - current_x
            offset_y = node_y - current_y

            dot_product = (
                offset_x * dx
                + offset_y * dy
            )

            if dot_product <= 0:
                continue

            distance = (
                abs(offset_x)
                + abs(offset_y)
            )

            score = (
                dot_product,
                -distance,
            )

            if (
                best_score is None
                or score > best_score
            ):
                best_score = score
                best_node = node

        return best_node