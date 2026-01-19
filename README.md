# Cannon Game

A simple 2D physics-based targeting game built with Pygame.

## Gameplay

Aim your cannon at a target on the ground by adjusting the angle and velocity of your shot. The cannonball follows realistic projectile motion, and you score points based on where it lands on the target.

**Scoring:**
- Bullseye (orange center): 10 points
- Middle ring (yellow): 5 points
- Outer ring (red): 1 point

## Controls

- **UP/DOWN arrows**: Adjust cannon angle (0-90°)
- **ENTER**: Confirm angle, then enter velocity
- **Type numbers**: Enter velocity in feet per second
- **SPACE**: Start next round after a shot
- **ESC**: Quit game

## Installation

```bash
pip install -r requirements.txt
```

## Running the Game

```bash
python cannon_game.py
```

## Physics

- Gravity: 32.2 ft/s²
- Projectile motion with realistic parabolic trajectories
- Distance displayed in feet
