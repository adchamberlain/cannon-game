"""
Cannon Game - A simple 2D physics-based targeting game using Pygame.

Hit targets at random distances by choosing the angle and power of your cannon shot.
Scoring: Bullseye (10 pts), Middle ring (5 pts), Outer ring (1 pt)
"""

import pygame
import math
import random

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH = 1200
HEIGHT = 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cannon Game")

# Colors
SKY_BLUE = (135, 206, 235)
GRASS_GREEN = (34, 139, 34)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GRAY = (100, 100, 100)
BROWN = (139, 69, 19)

# Physics constants
GRAVITY = 32.2  # ft/s²
PIXELS_PER_FOOT = 3  # Scale factor for display

# Target ring sizes (in pixels)
BULLSEYE_RADIUS = 10
MIDDLE_RADIUS = 25
OUTER_RADIUS = 40

# Game state
class GameState:
    def __init__(self):
        self.reset_round()
        self.score = 0
        self.rounds_played = 0
        self.input_mode = "angle"  # "angle", "power", or "firing"
        self.angle_input = ""
        self.power_input = ""

    def reset_round(self):
        self.cannon_x = 50
        self.cannon_y = HEIGHT - 100  # Ground level
        self.target_x = random.randint(400, WIDTH - 100)
        self.target_y = HEIGHT - 100  # Target is flat on ground
        self.ball_x = None
        self.ball_y = None
        self.prev_ball_x = None
        self.prev_ball_y = None
        self.ball_vx = 0
        self.ball_vy = 0
        self.is_firing = False
        self.shot_complete = False
        self.last_hit = None
        self.trajectory = []  # Store trajectory points for drawing
        # Impact effects
        self.impact_x = None
        self.impact_y = None
        self.impact_type = None  # "ground", "bullseye", "middle", "outer"
        self.debris = []  # For bullseye explosion pieces
        self.smoke_puffs = []  # For ground impact smoke

    def new_round(self):
        self.reset_round()
        self.input_mode = "angle"
        self.angle_input = ""
        self.power_input = ""
        self.rounds_played += 1


def draw_cannon(screen, x, y, angle):
    """Draw the cannon at position (x, y) pointing at the given angle."""
    # Cannon base (rectangle)
    pygame.draw.rect(screen, BROWN, (x - 20, y, 40, 30))

    # Cannon wheels
    pygame.draw.circle(screen, BLACK, (x - 10, y + 30), 12)
    pygame.draw.circle(screen, BLACK, (x + 10, y + 30), 12)

    # Cannon barrel
    barrel_length = 50
    end_x = x + barrel_length * math.cos(math.radians(angle))
    end_y = y - barrel_length * math.sin(math.radians(angle))
    pygame.draw.line(screen, GRAY, (x, y), (end_x, end_y), 10)


def draw_target(screen, x, y):
    """Draw the target as horizontal ellipses (flat on ground)."""
    # Ellipse height is reduced to give perspective of laying flat
    perspective = 0.3  # How flat the ellipses look

    # Outer ring (1 point) - red
    outer_rect = (x - OUTER_RADIUS, y - int(OUTER_RADIUS * perspective),
                  OUTER_RADIUS * 2, int(OUTER_RADIUS * 2 * perspective))
    pygame.draw.ellipse(screen, RED, outer_rect)

    # Middle ring (5 points) - yellow
    middle_rect = (x - MIDDLE_RADIUS, y - int(MIDDLE_RADIUS * perspective),
                   MIDDLE_RADIUS * 2, int(MIDDLE_RADIUS * 2 * perspective))
    pygame.draw.ellipse(screen, YELLOW, middle_rect)

    # Bullseye (10 points) - orange/gold center
    bullseye_rect = (x - BULLSEYE_RADIUS, y - int(BULLSEYE_RADIUS * perspective),
                     BULLSEYE_RADIUS * 2, int(BULLSEYE_RADIUS * 2 * perspective))
    pygame.draw.ellipse(screen, ORANGE, bullseye_rect)


def draw_ground(screen):
    """Draw the ground."""
    ground_top = HEIGHT - 100  # Match physics ground level
    pygame.draw.rect(screen, GRASS_GREEN, (0, ground_top, WIDTH, 100))


def draw_ui(screen, state, current_angle):
    """Draw the user interface elements."""
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 28)

    # Score display
    score_text = font.render(f"Score: {state.score}", True, BLACK)
    screen.blit(score_text, (10, 10))

    # Round display
    round_text = font.render(f"Round: {state.rounds_played + 1}", True, BLACK)
    screen.blit(round_text, (10, 45))

    # Distance to target
    distance = (state.target_x - state.cannon_x) / PIXELS_PER_FOOT
    dist_text = small_font.render(f"Target distance: {distance:.0f} ft", True, BLACK)
    screen.blit(dist_text, (10, 85))

    # Input prompts
    if state.input_mode == "angle":
        prompt = f"Angle: {current_angle}° (UP/DOWN to adjust, ENTER to confirm)"
        color = BLACK
    elif state.input_mode == "power":
        prompt = f"Angle: {current_angle}° | Enter velocity (ft/s): {state.power_input}_"
        color = BLACK
    elif state.is_firing:
        prompt = "Firing..."
        color = RED
    elif state.shot_complete:
        if state.last_hit:
            prompt = f"{state.last_hit} - Press SPACE for next round"
        else:
            prompt = "Miss! - Press SPACE for next round"
        color = BLACK
    else:
        prompt = ""
        color = BLACK

    prompt_text = font.render(prompt, True, color)
    screen.blit(prompt_text, (WIDTH // 2 - 200, HEIGHT - 40))


def draw_trajectory(screen, trajectory):
    """Draw the trajectory path."""
    if len(trajectory) > 1:
        pygame.draw.lines(screen, GRAY, False, trajectory, 2)


def draw_ground_impact(screen, x, y, smoke_puffs):
    """Draw crater and smoke for ground impact."""
    # Draw crater (dark ellipse in ground)
    crater_width = 30
    crater_height = 10
    pygame.draw.ellipse(screen, BROWN, (x - crater_width // 2, y - crater_height // 2, crater_width, crater_height))
    pygame.draw.ellipse(screen, BLACK, (x - crater_width // 2 + 3, y - crater_height // 2 + 2, crater_width - 6, crater_height - 4))

    # Draw smoke puffs
    for puff in smoke_puffs:
        smoke_surface = pygame.Surface((puff['size'] * 2, puff['size'] * 2), pygame.SRCALPHA)
        pygame.draw.circle(smoke_surface, (150, 150, 150, puff['alpha']), (puff['size'], puff['size']), puff['size'])
        screen.blit(smoke_surface, (puff['x'] - puff['size'], puff['y'] - puff['size']))


def draw_target_with_hole(screen, target_x, target_y, hole_x, hole_y):
    """Draw horizontal target with a hole where the cannonball hit."""
    perspective = 0.3

    # Draw the target normally first
    outer_rect = (target_x - OUTER_RADIUS, target_y - int(OUTER_RADIUS * perspective),
                  OUTER_RADIUS * 2, int(OUTER_RADIUS * 2 * perspective))
    pygame.draw.ellipse(screen, RED, outer_rect)

    middle_rect = (target_x - MIDDLE_RADIUS, target_y - int(MIDDLE_RADIUS * perspective),
                   MIDDLE_RADIUS * 2, int(MIDDLE_RADIUS * 2 * perspective))
    pygame.draw.ellipse(screen, YELLOW, middle_rect)

    bullseye_rect = (target_x - BULLSEYE_RADIUS, target_y - int(BULLSEYE_RADIUS * perspective),
                     BULLSEYE_RADIUS * 2, int(BULLSEYE_RADIUS * 2 * perspective))
    pygame.draw.ellipse(screen, ORANGE, bullseye_rect)

    # Draw the hole as an ellipse
    hole_radius = 12
    hole_rect = (int(hole_x) - hole_radius, int(hole_y) - int(hole_radius * perspective),
                 hole_radius * 2, int(hole_radius * 2 * perspective))
    pygame.draw.ellipse(screen, BLACK, hole_rect)


def draw_debris(screen, debris):
    """Draw exploding debris pieces."""
    for piece in debris:
        # Draw each piece as a small polygon
        points = []
        for i in range(4):
            angle = math.radians(piece['rotation'] + i * 90)
            px = piece['x'] + math.cos(angle) * piece['size']
            py = piece['y'] + math.sin(angle) * piece['size']
            points.append((px, py))
        pygame.draw.polygon(screen, piece['color'], points)


def update_debris(debris, dt):
    """Update debris positions with physics."""
    for piece in debris:
        piece['vy'] += GRAVITY * 3 * dt  # Gravity on debris
        piece['x'] += piece['vx'] * dt
        piece['y'] += piece['vy'] * dt
        piece['rotation'] += 200 * dt  # Spin


def fire_cannon(state, angle, velocity):
    """Initialize the cannonball's trajectory."""
    state.ball_x = float(state.cannon_x)
    state.ball_y = float(state.cannon_y)
    state.ball_vx = velocity * math.cos(math.radians(angle)) * PIXELS_PER_FOOT
    state.ball_vy = -velocity * math.sin(math.radians(angle)) * PIXELS_PER_FOOT  # Negative because y increases downward
    state.is_firing = True
    state.trajectory = [(int(state.ball_x), int(state.ball_y))]


def update_ball(state, dt):
    """Update the cannonball position using physics."""
    if not state.is_firing:
        return

    # Store previous position for crossing detection
    state.prev_ball_x = state.ball_x
    state.prev_ball_y = state.ball_y

    # Update velocity (gravity affects vertical velocity)
    state.ball_vy += GRAVITY * PIXELS_PER_FOOT * dt

    # Update position
    state.ball_x += state.ball_vx * dt
    state.ball_y += state.ball_vy * dt

    # Add to trajectory
    state.trajectory.append((int(state.ball_x), int(state.ball_y)))

    # Check for ground collision or out of bounds
    ground_y = HEIGHT - 100

    if state.ball_y >= ground_y:
        # Add final point at ground level
        state.trajectory.append((int(state.ball_x), ground_y))
        state.impact_x = state.ball_x
        state.impact_y = ground_y

        # Check if ball landed on the target (horizontal distance)
        check_hit(state)

        # If no target hit, it's a ground miss
        if state.impact_type is None:
            state.impact_type = "ground"
            state.smoke_puffs = generate_smoke(state.ball_x, ground_y)

        state.is_firing = False
        state.shot_complete = True
    elif state.ball_x > WIDTH or state.ball_x < 0:
        state.is_firing = False
        state.shot_complete = True


def generate_debris(x, y):
    """Generate debris pieces for bullseye explosion."""
    debris = []
    colors = [RED, YELLOW, ORANGE, BROWN]
    for _ in range(12):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(50, 150)
        size = random.randint(5, 15)
        debris.append({
            'x': x,
            'y': y,
            'vx': math.cos(angle) * speed,
            'vy': math.sin(angle) * speed - 50,  # Initial upward bias
            'size': size,
            'color': random.choice(colors),
            'rotation': random.uniform(0, 360)
        })
    return debris


def generate_smoke(x, y):
    """Generate smoke puffs for ground impact."""
    puffs = []
    for _ in range(8):
        offset_x = random.uniform(-20, 20)
        offset_y = random.uniform(-30, 0)
        size = random.randint(10, 25)
        puffs.append({
            'x': x + offset_x,
            'y': y + offset_y,
            'size': size,
            'alpha': 200
        })
    return puffs


def check_hit(state):
    """Check if the cannonball hit the target based on horizontal distance. Called when ball lands."""
    # Calculate horizontal distance from landing point to target center
    dx = abs(state.impact_x - state.target_x)

    if dx <= BULLSEYE_RADIUS:
        state.score += 10
        state.last_hit = "BULLSEYE! +10 points"
        state.impact_type = "bullseye"
        state.debris = generate_debris(state.impact_x, state.impact_y)
        return True
    elif dx <= MIDDLE_RADIUS:
        state.score += 5
        state.last_hit = "Middle ring! +5 points"
        state.impact_type = "middle"
        return True
    elif dx <= OUTER_RADIUS:
        state.score += 1
        state.last_hit = "Outer ring! +1 point"
        state.impact_type = "outer"
        return True

    return False


def main():
    clock = pygame.time.Clock()
    state = GameState()
    running = True
    current_angle = 45  # Default angle for display
    angle_adjust_timer = 0  # Timer for continuous angle adjustment
    angle_adjust_delay = 0.05  # Seconds between angle changes when holding key

    while running:
        dt = clock.tick(60) / 1000.0  # Delta time in seconds

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif state.input_mode == "angle":
                    if event.key == pygame.K_RETURN:
                        state.input_mode = "power"

                elif state.input_mode == "power":
                    if event.key == pygame.K_RETURN and state.power_input:
                        try:
                            velocity = int(state.power_input)
                            if velocity > 0:
                                state.input_mode = "firing"
                                fire_cannon(state, current_angle, velocity)
                        except ValueError:
                            state.power_input = ""
                    elif event.key == pygame.K_BACKSPACE:
                        state.power_input = state.power_input[:-1]
                    elif event.unicode.isdigit() and len(state.power_input) < 3:
                        state.power_input += event.unicode

                elif state.shot_complete:
                    if event.key == pygame.K_SPACE:
                        state.new_round()
                        current_angle = 45

        # Continuous angle adjustment when holding UP/DOWN keys
        if state.input_mode == "angle":
            keys = pygame.key.get_pressed()
            angle_adjust_timer += dt
            if angle_adjust_timer >= angle_adjust_delay:
                if keys[pygame.K_UP]:
                    current_angle = min(90, current_angle + 1)
                    angle_adjust_timer = 0
                elif keys[pygame.K_DOWN]:
                    current_angle = max(0, current_angle - 1)
                    angle_adjust_timer = 0

        # Update physics
        update_ball(state, dt)

        # Update debris animation
        if state.debris:
            update_debris(state.debris, dt)

        # Drawing
        screen.fill(SKY_BLUE)
        draw_ground(screen)

        # Draw ground impact effect (crater and smoke)
        if state.shot_complete and state.impact_type == "ground":
            draw_ground_impact(screen, state.impact_x, state.impact_y, state.smoke_puffs)

        draw_trajectory(screen, state.trajectory)

        # Draw target based on impact type
        if state.impact_type == "bullseye":
            # Target destroyed - draw debris instead
            draw_debris(screen, state.debris)
        elif state.impact_type in ("middle", "outer"):
            # Target with hole
            draw_target_with_hole(screen, state.target_x, state.target_y, state.impact_x, state.impact_y)
        else:
            # Normal target
            draw_target(screen, state.target_x, state.target_y)

        draw_cannon(screen, state.cannon_x, state.cannon_y, current_angle)

        # Draw cannonball if firing
        if state.is_firing and state.ball_x is not None:
            pygame.draw.circle(screen, BLACK, (int(state.ball_x), int(state.ball_y)), 8)

        draw_ui(screen, state, current_angle)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
