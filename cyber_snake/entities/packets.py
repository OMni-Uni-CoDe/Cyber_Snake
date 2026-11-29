"""Network packet entities for Cyber Snake."""

from dataclasses import dataclass
from enum import Enum
import random

import pygame

import settings


class PacketType(Enum):
    """Types of network objects that can appear in the network."""

    DATA = "DATA"
    INTEL = "INTEL"
    CREDENTIAL = "CREDENTIAL"
    MALWARE = "MALWARE"
    EXPLOIT = "EXPLOIT"


@dataclass(frozen=True)
class PacketProfile:
    """Gameplay properties belonging to a packet type."""

    points: int
    chain_change: int
    trace_change: int
    color: tuple


PACKET_PROFILES = {
    PacketType.DATA: PacketProfile(
        points=settings.DATA_POINTS,
        chain_change=1,
        trace_change=3,
        color=settings.GREEN,
    ),
    PacketType.INTEL: PacketProfile(
        points=settings.INTEL_POINTS,
        chain_change=1,
        trace_change=6,
        color=settings.CYAN,
    ),
    PacketType.CREDENTIAL: PacketProfile(
        points=settings.CREDENTIAL_POINTS,
        chain_change=2,
        trace_change=10,
        color=settings.YELLOW,
    ),
    PacketType.MALWARE: PacketProfile(
        points=-100,
        chain_change=-1,
        trace_change=12,
        color=settings.RED,
    ),
    PacketType.EXPLOIT: PacketProfile(
        points=150,
        chain_change=0,
        trace_change=8,
        color=settings.PURPLE,
    ),
}


class Packet:
    """A collectible or hazardous network packet."""

    def __init__(self, packet_type, position):
        self.packet_type = packet_type
        self.position = position

    @property
    def profile(self):
        """Return the gameplay profile for this packet."""
        return PACKET_PROFILES[self.packet_type]

    @property
    def points(self):
        """Return the packet's score value."""
        return self.profile.points

    @property
    def chain_change(self):
        """Return how the packet changes chain length."""
        return self.profile.chain_change

    @property
    def trace_change(self):
        """Return how much network trace this packet generates."""
        return self.profile.trace_change

    def draw(self, surface):
        """Draw the packet on the network grid."""
        grid_x, grid_y = self.position

        pixel_x = grid_x * settings.CELL_SIZE
        pixel_y = grid_y * settings.CELL_SIZE

        center = (
            pixel_x + settings.CELL_SIZE // 2,
            pixel_y + settings.CELL_SIZE // 2,
        )

        radius = settings.CELL_SIZE // 2 - 3

        pygame.draw.circle(
            surface,
            self.profile.color,
            center,
            radius,
        )

    @classmethod
    def spawn(cls, occupied_positions, packet_type=None):
        """Spawn a packet at an unoccupied grid position."""

        if packet_type is None:
            packet_type = random_packet_type()

        while True:
            position = (
                random.randrange(settings.GRID_COLUMNS),
                random.randrange(settings.GRID_ROWS),
            )

            if position not in occupied_positions:
                return cls(packet_type, position)


def random_packet_type():
    """Choose a packet type using gameplay-oriented probabilities."""

    roll = random.random()

    if roll < 0.55:
        return PacketType.DATA

    if roll < 0.75:
        return PacketType.INTEL

    if roll < 0.88:
        return PacketType.EXPLOIT

    if roll < 0.97:
        return PacketType.CREDENTIAL

    return PacketType.MALWARE