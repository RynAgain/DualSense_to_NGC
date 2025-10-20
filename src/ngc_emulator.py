"""
NGC Console Emulator

This module simulates a GameCube console for testing the adapter without
physical hardware. It provides visual feedback and logging of controller states.

Features:
- Simulates NGC polling behavior
- Visual representation of controller state
- Timing verification
- Logged output for debugging
- Latency measurement
"""

import pygame
import time
from typing import Optional, List, Tuple
from dataclasses import dataclass
from collections import deque

from ngc_protocol import NGCControllerState, NGCPollCommand, POLL_INTERVAL_MS


# Display constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

# Colors
COLOR_BG = (30, 30, 40)
COLOR_TEXT = (220, 220, 220)
COLOR_BUTTON_OFF = (60, 60, 70)
COLOR_BUTTON_ON = (100, 200, 100)
COLOR_STICK_BG = (50, 50, 60)
COLOR_STICK_CENTER = (80, 80, 90)
COLOR_STICK_INDICATOR = (200, 100, 100)
COLOR_TRIGGER_BG = (50, 50, 60)
COLOR_TRIGGER_FILL = (100, 150, 200)


@dataclass
class TimingStats:
    """Statistics for timing and latency measurements."""
    poll_intervals: deque = None  # Last N poll intervals
    response_times: deque = None  # Last N response times
    max_history: int = 100
    
    def __post_init__(self):
        if self.poll_intervals is None:
            self.poll_intervals = deque(maxlen=self.max_history)
        if self.response_times is None:
            self.response_times = deque(maxlen=self.max_history)
    
    def add_poll_interval(self, interval_ms: float):
        """Add a poll interval measurement."""
        self.poll_intervals.append(interval_ms)
    
    def add_response_time(self, time_us: float):
        """Add a response time measurement."""
        self.response_times.append(time_us)
    
    def get_avg_poll_interval(self) -> float:
        """Get average poll interval in ms."""
        if not self.poll_intervals:
            return 0.0
        return sum(self.poll_intervals) / len(self.poll_intervals)
    
    def get_avg_response_time(self) -> float:
        """Get average response time in µs."""
        if not self.response_times:
            return 0.0
        return sum(self.response_times) / len(self.response_times)


class NGCEmulator:
    """
    Emulates a GameCube console for testing controller adapters.
    
    This provides a visual interface showing the current controller state
    and timing information, simulating how the console would poll and
    receive data from the controller.
    """
    
    def __init__(self):
        """Initialize the emulator."""
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("NGC Controller Emulator")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        
        self.running = False
        self.controller_state = NGCControllerState()
        self.stats = TimingStats()
        self.last_poll_time = 0.0
        self.poll_command = NGCPollCommand(rumble=False)
        
        # Log buffer for displaying recent events
        self.log_buffer: deque = deque(maxlen=10)
    
    def log(self, message: str):
        """Add a message to the log buffer."""
        timestamp = time.time()
        self.log_buffer.append((timestamp, message))
        print(f"[{timestamp:.3f}] {message}")
    
    def update_controller_state(self, state: NGCControllerState):
        """
        Update the controller state (simulates receiving data from controller).
        
        Args:
            state: New controller state
        """
        self.controller_state = state
        
        # Calculate response time (simulated)
        response_time = 256.0  # 64 bits * 4µs/bit
        self.stats.add_response_time(response_time)
    
    def poll_controller(self) -> NGCPollCommand:
        """
        Simulate console polling the controller.
        
        Returns:
            NGCPollCommand: The poll command sent to controller
        """
        current_time = time.time() * 1000  # Convert to ms
        
        if self.last_poll_time > 0:
            interval = current_time - self.last_poll_time
            self.stats.add_poll_interval(interval)
        
        self.last_poll_time = current_time
        return self.poll_command
    
    def draw_button(self, x: int, y: int, width: int, height: int, 
                   label: str, pressed: bool):
        """Draw a button indicator."""
        color = COLOR_BUTTON_ON if pressed else COLOR_BUTTON_OFF
        pygame.draw.rect(self.screen, color, (x, y, width, height), border_radius=5)
        pygame.draw.rect(self.screen, COLOR_TEXT, (x, y, width, height), 2, border_radius=5)
        
        text = self.font.render(label, True, COLOR_TEXT)
        text_rect = text.get_rect(center=(x + width // 2, y + height // 2))
        self.screen.blit(text, text_rect)
    
    def draw_stick(self, center_x: int, center_y: int, radius: int,
                   x_value: int, y_value: int, label: str):
        """
        Draw an analog stick indicator.
        
        Args:
            center_x, center_y: Center position of the stick display
            radius: Radius of the stick area
            x_value, y_value: Stick values (0-255, center=128)
            label: Label for the stick
        """
        # Draw background circle
        pygame.draw.circle(self.screen, COLOR_STICK_BG, (center_x, center_y), radius)
        pygame.draw.circle(self.screen, COLOR_TEXT, (center_x, center_y), radius, 2)
        
        # Draw center point
        pygame.draw.circle(self.screen, COLOR_STICK_CENTER, (center_x, center_y), 3)
        
        # Convert NGC values (0-255) to display coordinates
        # NGC: 0=left/down, 128=center, 255=right/up
        norm_x = (x_value - 128) / 128.0  # -1.0 to 1.0
        norm_y = (y_value - 128) / 128.0  # -1.0 to 1.0
        
        # Invert Y for display (screen Y increases downward)
        display_x = center_x + int(norm_x * (radius - 10))
        display_y = center_y - int(norm_y * (radius - 10))
        
        # Draw stick position indicator
        pygame.draw.circle(self.screen, COLOR_STICK_INDICATOR, (display_x, display_y), 8)
        pygame.draw.circle(self.screen, COLOR_TEXT, (display_x, display_y), 8, 2)
        
        # Draw label
        text = self.small_font.render(label, True, COLOR_TEXT)
        text_rect = text.get_rect(center=(center_x, center_y + radius + 20))
        self.screen.blit(text, text_rect)
        
        # Draw values
        value_text = self.small_font.render(f"({x_value}, {y_value})", True, COLOR_TEXT)
        value_rect = value_text.get_rect(center=(center_x, center_y + radius + 40))
        self.screen.blit(value_text, value_rect)
    
    def draw_trigger(self, x: int, y: int, width: int, height: int,
                    value: int, label: str):
        """
        Draw a trigger indicator.
        
        Args:
            x, y: Top-left position
            width, height: Dimensions
            value: Trigger value (0-255)
            label: Label for the trigger
        """
        # Draw background
        pygame.draw.rect(self.screen, COLOR_TRIGGER_BG, (x, y, width, height))
        pygame.draw.rect(self.screen, COLOR_TEXT, (x, y, width, height), 2)
        
        # Draw fill based on value
        fill_height = int((value / 255.0) * height)
        if fill_height > 0:
            pygame.draw.rect(self.screen, COLOR_TRIGGER_FILL,
                           (x, y + height - fill_height, width, fill_height))
        
        # Draw label
        text = self.small_font.render(label, True, COLOR_TEXT)
        text_rect = text.get_rect(center=(x + width // 2, y - 15))
        self.screen.blit(text, text_rect)
        
        # Draw value
        value_text = self.small_font.render(str(value), True, COLOR_TEXT)
        value_rect = value_text.get_rect(center=(x + width // 2, y + height + 15))
        self.screen.blit(value_text, value_rect)
    
    def draw_stats(self):
        """Draw timing statistics."""
        stats_x = 20
        stats_y = WINDOW_HEIGHT - 120
        
        avg_poll = self.stats.get_avg_poll_interval()
        avg_response = self.stats.get_avg_response_time()
        
        stats_lines = [
            f"Avg Poll Interval: {avg_poll:.2f} ms (target: {POLL_INTERVAL_MS:.2f} ms)",
            f"Avg Response Time: {avg_response:.2f} µs",
            f"Total Latency: {avg_poll + avg_response/1000:.2f} ms",
            f"Frame Budget (60fps): {16.67:.2f} ms"
        ]
        
        for i, line in enumerate(stats_lines):
            text = self.small_font.render(line, True, COLOR_TEXT)
            self.screen.blit(text, (stats_x, stats_y + i * 20))
    
    def draw_log(self):
        """Draw recent log messages."""
        log_x = WINDOW_WIDTH - 300
        log_y = 20
        
        title = self.font.render("Event Log:", True, COLOR_TEXT)
        self.screen.blit(title, (log_x, log_y))
        
        for i, (timestamp, message) in enumerate(self.log_buffer):
            text = self.small_font.render(message[:40], True, COLOR_TEXT)
            self.screen.blit(text, (log_x, log_y + 30 + i * 18))
    
    def draw(self):
        """Draw the entire emulator interface."""
        self.screen.fill(COLOR_BG)
        
        # Title
        title = self.font.render("NGC Controller Emulator", True, COLOR_TEXT)
        self.screen.blit(title, (20, 20))
        
        state = self.controller_state
        
        # Face buttons (right side)
        button_size = 50
        button_spacing = 70
        button_base_x = 550
        button_base_y = 150
        
        self.draw_button(button_base_x, button_base_y, button_size, button_size, "A", state.button_a)
        self.draw_button(button_base_x - button_spacing, button_base_y, button_size, button_size, "B", state.button_b)
        self.draw_button(button_base_x, button_base_y - button_spacing, button_size, button_size, "X", state.button_x)
        self.draw_button(button_base_x, button_base_y + button_spacing, button_size, button_size, "Y", state.button_y)
        
        # Shoulder buttons
        self.draw_button(50, 80, 60, 30, "L", state.button_l)
        self.draw_button(150, 80, 60, 30, "R", state.button_r)
        self.draw_button(250, 80, 60, 30, "Z", state.button_z)
        
        # Start button
        self.draw_button(350, 80, 80, 30, "START", state.button_start)
        
        # D-pad
        dpad_x = 100
        dpad_y = 300
        dpad_size = 40
        dpad_spacing = 50
        
        self.draw_button(dpad_x, dpad_y - dpad_spacing, dpad_size, dpad_size, "↑", state.dpad_up)
        self.draw_button(dpad_x, dpad_y + dpad_spacing, dpad_size, dpad_size, "↓", state.dpad_down)
        self.draw_button(dpad_x - dpad_spacing, dpad_y, dpad_size, dpad_size, "←", state.dpad_left)
        self.draw_button(dpad_x + dpad_spacing, dpad_y, dpad_size, dpad_size, "→", state.dpad_right)
        
        # Analog sticks
        self.draw_stick(280, 250, 60, state.stick_x, state.stick_y, "Main Stick")
        self.draw_stick(420, 250, 50, state.cstick_x, state.cstick_y, "C-Stick")
        
        # Triggers
        self.draw_trigger(650, 80, 40, 120, state.trigger_l, "L")
        self.draw_trigger(710, 80, 40, 120, state.trigger_r, "R")
        
        # Statistics
        self.draw_stats()
        
        # Log
        self.draw_log()
        
        pygame.display.flip()
    
    def handle_events(self) -> bool:
        """
        Handle pygame events.
        
        Returns:
            bool: True to continue running, False to quit
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r:
                    # Toggle rumble
                    self.poll_command.rumble = not self.poll_command.rumble
                    self.log(f"Rumble: {'ON' if self.poll_command.rumble else 'OFF'}")
        
        return True
    
    def run(self):
        """Run the emulator main loop."""
        self.running = True
        self.log("Emulator started")
        
        while self.running:
            # Handle events
            if not self.handle_events():
                break
            
            # Simulate polling
            self.poll_controller()
            
            # Draw interface
            self.draw()
            
            # Maintain frame rate
            self.clock.tick(FPS)
        
        self.log("Emulator stopped")
        pygame.quit()


if __name__ == "__main__":
    # Run emulator standalone for testing
    emulator = NGCEmulator()
    
    # Create a test state with some inputs
    test_state = NGCControllerState(
        button_a=True,
        button_b=False,
        stick_x=180,
        stick_y=100,
        cstick_x=128,
        cstick_y=200,
        trigger_l=128,
        trigger_r=64
    )
    
    emulator.update_controller_state(test_state)
    emulator.log("Test controller state loaded")
    
    print("\nNGC Emulator Controls:")
    print("  ESC - Quit")
    print("  R - Toggle rumble")
    print("\nStarting emulator...")
    
    emulator.run()