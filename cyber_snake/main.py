"""Cyber Snake - Network Intrusion Simulator."""

import random

import pygame

import settings
from entities.packets import Packet
from entities.snake import DataChain
from systems.grid_movement import GridMovement
from systems.network import Network
from systems.trace import TraceManager


class CyberSnakeGame:
    """Coordinate the Cyber Snake game systems."""

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode(
            (
                settings.WINDOW_WIDTH,
                settings.WINDOW_HEIGHT,
            )
        )

        pygame.display.set_caption(
            settings.WINDOW_TITLE
        )

        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(None, 28)
        self.large_font = pygame.font.Font(None, 64)

        self.running = True
        self.game_over = False
        self.score = 0

        self.network = Network()
        self.movement = GridMovement(self.network)
        self.trace = TraceManager()
        self.chain = DataChain()
        self.packets = []

        self.reset()

    def reset(self):
        """Start a new intrusion run."""

        self.network.generate()

        self.trace.reset()

        initial_route = self.network.initial_route(
            length=settings.STARTING_CHAIN_LENGTH + 1
        )

        self.chain.reset(
            list(
                reversed(
                    initial_route[:-1]
                )
            )
        )

        self.score = 0
        self.game_over = False

        self._spawn_packets()

    def _spawn_packets(self):
        """Create packets on valid network positions."""

        self.packets = []

        occupied_positions = {
            node.position
            for node in self.network.nodes
        }

        occupied_positions.update(
            self.chain.segments
        )

        available_positions = [
            node.position
            for node in self.network.nodes
            if (
                not node.blocks_movement
                and node.position not in occupied_positions
            )
        ]

        random.shuffle(available_positions)

        packet_types = [
            None,
            None,
            None,
            None,
            None,
        ]

        for packet_type, position in zip(
            packet_types,
            available_positions,
        ):
            packet = Packet.spawn(
                {position},
                packet_type=packet_type,
            )

            packet.position = position

            self.packets.append(packet)

    def handle_events(self):
        """Process player input and window events."""

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                self.running = False
                return

            if self.game_over:
                if event.key == pygame.K_r:
                    self.reset()

                continue

            if event.key in (
                pygame.K_UP,
                pygame.K_w,
            ):
                self.chain.set_direction(
                    (0, -1)
                )

            elif event.key in (
                pygame.K_DOWN,
                pygame.K_s,
            ):
                self.chain.set_direction(
                    (0, 1)
                )

            elif event.key in (
                pygame.K_LEFT,
                pygame.K_a,
            ):
                self.chain.set_direction(
                    (-1, 0)
                )

            elif event.key in (
                pygame.K_RIGHT,
                pygame.K_d,
            ):
                self.chain.set_direction(
                    (1, 0)
                )

    def update(self):
        """Advance one free-grid movement step."""

        if self.game_over:
            return

        destination = self.movement.destination(
            self.chain.head,
            self.chain.next_direction,
        )

        if destination is None:
            return

        node = self.network.get_node(destination)

        if node is not None and node.blocks_movement:
            self.game_over = True
            return

        new_head = self.chain.move_to(destination)

        if self.chain.collides_with_self():
            self.game_over = True
            return

        self._handle_node_collision(new_head)
        self._handle_packet_collision(new_head)

        if self.trace.is_complete:
            self.game_over = True

        if not self.game_over:
            self.chain.remove_tail()

    def _outside_grid(self, position):
        """Return whether a position is outside the game grid."""

        x, y = position

        return (
            x < 0
            or x >= settings.GRID_COLUMNS
            or y < 0
            or y >= settings.GRID_ROWS
        )

    def _handle_node_collision(self, position):
        """Apply the effect of a network node."""

        node = self.network.get_node(position)

        if node is None:
            return

        if node.blocks_movement:
            self.game_over = True
            return

        trace_change = node.trigger()

        if trace_change:
            self.trace.add(trace_change)

        if node.node_type.value == "SERVER":
            self.score += 500
            node.deactivate()

        elif node.node_type.value == "EXTRACTION":
            self.score += 1000
            self.game_over = True

    def _handle_packet_collision(self, position):
        """Collect a packet occupying the current position."""

        collected = None

        for packet in self.packets:

            if packet.position == position:
                collected = packet
                break

        if collected is None:
            return

        self.score += collected.points

        self.trace.add(
            collected.trace_change
        )

        if collected.chain_change > 0:
            for _ in range(collected.chain_change):
                self.chain.segments.append(
                    self.chain.segments[-1]
                )

        elif collected.chain_change < 0:
            self.chain.shrink(
                abs(collected.chain_change)
            )

        self.packets.remove(collected)

        self._spawn_replacement_packet()

    def _spawn_replacement_packet(self):
        """Spawn one replacement packet when possible."""

        occupied_positions = {
            node.position
            for node in self.network.nodes
        }

        occupied_positions.update(
            self.chain.segments
        )

        occupied_positions.update(
            packet.position
            for packet in self.packets
        )

        available_positions = [
            node.position
            for node in self.network.nodes
            if (
                not node.blocks_movement
                and node.position not in occupied_positions
            )
        ]

        if not available_positions:
            return

        position = random.choice(
            available_positions
        )

        packet = Packet.spawn(
            {position},
        )

        packet.position = position

        self.packets.append(packet)

    def draw(self):
        """Render the current game state."""

        self.screen.fill(settings.BACKGROUND)

        self._draw_grid()
        self.network.draw(self.screen)

        for packet in self.packets:
            packet.draw(self.screen)

        self.chain.draw(self.screen)

        self._draw_hud()

        if self.game_over:
            self._draw_game_over()

        pygame.display.flip()

    def _draw_grid(self):
        """Draw the background grid."""

        for x in range(
            0,
            settings.WINDOW_WIDTH,
            settings.CELL_SIZE,
        ):
            pygame.draw.line(
                self.screen,
                settings.GRID,
                (x, 0),
                (
                    x,
                    settings.WINDOW_HEIGHT,
                ),
            )

        for y in range(
            0,
            settings.WINDOW_HEIGHT,
            settings.CELL_SIZE,
        ):
            pygame.draw.line(
                self.screen,
                settings.GRID,
                (0, y),
                (
                    settings.WINDOW_WIDTH,
                    y,
                ),
            )

    def _draw_hud(self):
        """Draw score, trace, and objective information."""

        score_text = self.font.render(
            f"SCORE: {self.score}",
            True,
            settings.TEXT,
        )

        trace_text = self.font.render(
            (
                f"TRACE: {self.trace.value}% "
                f"[{self.trace.state}]"
            ),
            True,
            settings.TEXT,
        )

        target_text = self.font.render(
            "TARGET: SERVER",
            True,
            settings.GREEN,
        )

        extraction_text = self.font.render(
            "EXTRACT: PURPLE NODE",
            True,
            settings.PURPLE,
        )

        self.screen.blit(
            score_text,
            (15, 12),
        )

        self.screen.blit(
            trace_text,
            (15, 42),
        )

        self.screen.blit(
            target_text,
            (
                settings.WINDOW_WIDTH - 220,
                12,
            ),
        )

        self.screen.blit(
            extraction_text,
            (
                settings.WINDOW_WIDTH - 270,
                42,
            ),
        )

    def _draw_game_over(self):
        """Draw the run-ending overlay."""

        overlay = pygame.Surface(
            (
                settings.WINDOW_WIDTH,
                settings.WINDOW_HEIGHT,
            ),
            pygame.SRCALPHA,
        )

        overlay.fill(
            (
                0,
                0,
                0,
                190,
            )
        )

        self.screen.blit(
            overlay,
            (0, 0),
        )

        if self.trace.is_complete:
            title_text = "TRACE COMPLETE"

        elif self.network.get_node(
            self.chain.head
        ) is not None:
            title_text = "INTRUSION COMPLETE"

        else:
            title_text = "SYSTEM FAILURE"

        title = self.large_font.render(
            title_text,
            True,
            settings.RED,
        )

        score_text = self.font.render(
            f"Final Score: {self.score}",
            True,
            settings.TEXT,
        )

        restart_text = self.font.render(
            "Press R to restart or ESC to quit",
            True,
            settings.TEXT,
        )

        center_x = settings.WINDOW_WIDTH // 2
        center_y = settings.WINDOW_HEIGHT // 2

        self.screen.blit(
            title,
            title.get_rect(
                center=(
                    center_x,
                    center_y - 70,
                )
            ),
        )

        self.screen.blit(
            score_text,
            score_text.get_rect(
                center=(
                    center_x,
                    center_y,
                )
            ),
        )

        self.screen.blit(
            restart_text,
            restart_text.get_rect(
                center=(
                    center_x,
                    center_y + 55,
                )
            ),
        )

    def run(self):
        """Run the main game loop."""

        while self.running:

            self.handle_events()

            if not self.running:
                break

            self.update()
            self.draw()

            self.clock.tick(
                settings.START_SPEED
            )

        pygame.quit()


def main():
    """Start Cyber Snake."""

    game = CyberSnakeGame()
    game.run()


if __name__ == "__main__":
    main()