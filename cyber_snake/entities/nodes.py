"""Network node entities for Cyber Snake."""

from dataclasses import dataclass
from enum import Enum

import pygame

import settings


class NodeType(Enum):
    """Types of nodes that can exist in the network."""

    ROUTER = "ROUTER"
    SERVER = "SERVER"
    FIREWALL = "FIREWALL"
    HONEYPOT = "HONEYPOT"
    EXTRACTION = "EXTRACTION"
    INFECTED = "INFECTED"


@dataclass(frozen=True)
class NodeProfile:
    """Gameplay and visual properties for a node type."""

    color: tuple
    trace_change: int
    blocks_movement: bool
    objective: bool


NODE_PROFILES = {
    NodeType.ROUTER: NodeProfile(
        color=settings.CYAN,
        trace_change=0,
        blocks_movement=False,
        objective=False,
    ),
    NodeType.SERVER: NodeProfile(
        color=settings.GREEN,
        trace_change=5,
        blocks_movement=False,
        objective=True,
    ),
    NodeType.FIREWALL: NodeProfile(
        color=settings.RED,
        trace_change=0,
        blocks_movement=True,
        objective=False,
    ),
    NodeType.HONEYPOT: NodeProfile(
        color=settings.ORANGE,
        trace_change=20,
        blocks_movement=False,
        objective=False,
    ),
    NodeType.EXTRACTION: NodeProfile(
        color=settings.PURPLE,
        trace_change=0,
        blocks_movement=False,
        objective=True,
    ),
    NodeType.INFECTED: NodeProfile(
        color=settings.YELLOW,
        trace_change=15,
        blocks_movement=False,
        objective=False,
    ),
}


@dataclass
class NetworkNode:
    """A single node positioned on the network grid."""

    node_type: NodeType
    position: tuple[int, int]
    active: bool = True

    @property
    def profile(self):
        """Return the profile for this node."""
        return NODE_PROFILES[self.node_type]

    @property
    def color(self):
        """Return the node's display color."""
        return self.profile.color

    @property
    def blocks_movement(self):
        """Return whether this node blocks the data chain."""
        return self.profile.blocks_movement

    @property
    def is_objective(self):
        """Return whether this node can be part of an objective."""
        return self.profile.objective

    def trigger(self):
        """Activate the node's gameplay effect."""
        if not self.active:
            return 0

        return self.profile.trace_change

    def deactivate(self):
        """Deactivate the node."""
        self.active = False

    def draw(self, surface):
        """Render the node on the network grid."""

        grid_x, grid_y = self.position

        pixel_x = grid_x * settings.CELL_SIZE
        pixel_y = grid_y * settings.CELL_SIZE

        rect = pygame.Rect(
            pixel_x + 2,
            pixel_y + 2,
            settings.CELL_SIZE - 4,
            settings.CELL_SIZE - 4,
        )

        color = self.color if self.active else settings.TEXT_DIM

        pygame.draw.rect(
            surface,
            color,
            rect,
            width=2,
            border_radius=4,
        )

        # Objective nodes receive an inner marker.
        if self.is_objective and self.active:
            center = rect.center

            pygame.draw.circle(
                surface,
                color,
                center,
                3,
            )