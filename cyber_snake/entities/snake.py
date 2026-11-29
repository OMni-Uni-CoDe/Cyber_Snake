"""Player data-chain entity for Cyber Snake."""

import pygame

import settings


class DataChain:
    """Represents the player's connected data packets."""

    def __init__(self, start_positions=None):
        self.segments = []
        self.direction = (1, 0)
        self.next_direction = (1, 0)

        self.reset(start_positions)

    def reset(self, start_positions=None):
        """Reset the chain to its initial positions."""

        if start_positions is None:
            center_x = settings.GRID_COLUMNS // 2
            center_y = settings.GRID_ROWS // 2

            start_positions = [
                (center_x, center_y),
            ]

        self.segments = list(start_positions)

        if not self.segments:
            raise ValueError(
                "DataChain requires at least one starting position."
            )

        self.direction = (1, 0)
        self.next_direction = (1, 0)

    @property
    def head(self):
        """Return the current head position."""
        return self.segments[0]

    @property
    def length(self):
        """Return the current chain length."""
        return len(self.segments)

    def set_direction(self, direction):
        """Request a new movement direction."""

        opposite = (
            -self.direction[0],
            -self.direction[1],
        )

        if direction != opposite:
            self.next_direction = direction

    def move_to(self, position):
        """Move the head to a specific network position."""

        self.direction = self.next_direction

        self.segments.insert(0, position)

        return position

    def remove_tail(self):
        """Remove the last segment."""

        if len(self.segments) > 1:
            return self.segments.pop()

        return None

    def grow(self, amount=1):
        """Increase the chain length."""

        if amount < 0:
            return 0

        return amount

    def shrink(self, amount=1):
        """Sacrifice chain segments."""

        minimum_length = 1

        removable = max(
            0,
            len(self.segments) - minimum_length,
        )

        amount = min(amount, removable)

        for _ in range(amount):
            self.segments.pop()

        return amount

    def contains(self, position):
        """Check whether the chain occupies a position."""

        return position in self.segments

    def collides_with_self(self):
        """Check whether the head overlaps another segment."""

        return self.head in self.segments[1:]

    def draw(self, surface):
        """Render the connected data chain."""

        points = []

        for grid_x, grid_y in self.segments:
            points.append(
                (
                    grid_x * settings.CELL_SIZE
                    + settings.CELL_SIZE // 2,
                    grid_y * settings.CELL_SIZE
                    + settings.CELL_SIZE // 2,
                )
            )

        if not points:
            return

        # Draw the connected data stream first.
        if len(points) > 1:
            pygame.draw.lines(
                surface,
                settings.GREEN,
                False,
                points,
                width=10,
            )

            pygame.draw.lines(
                surface,
                settings.CYAN,
                False,
                points,
                width=4,
            )

        # Draw body segments on top of the data stream.
        for point in points[1:]:
            pygame.draw.circle(
                surface,
                settings.GREEN,
                point,
                7,
            )

            pygame.draw.circle(
                surface,
                settings.CYAN,
                point,
                4,
            )

        # Draw a larger, distinctive head.
        head = points[0]

        pygame.draw.circle(
            surface,
            settings.CYAN,
            head,
            10,
        )

        pygame.draw.circle(
            surface,
            settings.TEXT,
            head,
            5,
        )

        # Small directional/core marker.
        pygame.draw.circle(
            surface,
            settings.CYAN,
            head,
            2,
        )