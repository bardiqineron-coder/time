import pygame
import sys
import random

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TILE_SIZE = 40

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("One Day - Survival Game")
clock = pygame.time.Clock()

# Player class
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = TILE_SIZE
        self.height = TILE_SIZE
        self.speed = 5
        self.hunger = 100
        self.thirst = 100
        self.max_hunger = 100
        self.max_thirst = 100
        self.hunger_decrease_rate = 0.1
        self.thirst_decrease_rate = 0.15
        self.last_update = pygame.time.get_ticks()

    def move(self, dx, dy, obstacles):
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        # Check for collisions with obstacles
        player_rect = pygame.Rect(new_x, new_y, self.width, self.height)
        collision = False
        for obstacle in obstacles:
            if player_rect.colliderect(obstacle.rect):
                collision = True
                break
        
        if not collision:
            self.x = new_x
            self.y = new_y

    def update_needs(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > 1000:  # Update every second
            self.hunger = max(0, self.hunger - self.hunger_decrease_rate)
            self.thirst = max(0, self.thirst - self.thirst_decrease_rate)
            self.last_update = now

    def draw(self, screen):
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

# House class
class House:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.has_food = random.choice([True, False])
        self.has_water = random.choice([True, False])
        self.color = BROWN

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        # Draw door
        door_width = self.width // 4
        door_height = self.height // 2
        door_x = self.x + (self.width - door_width) // 2
        door_y = self.y + self.height - door_height
        pygame.draw.rect(screen, BLACK, (door_x, door_y, door_width, door_height))

    def check_resources(self, player):
        if self.has_food and self.rect.colliderect(player.get_rect()):
            self.has_food = False
            player.hunger = min(player.max_hunger, player.hunger + 30)
            return "food"
        if self.has_water and self.rect.colliderect(player.get_rect()):
            self.has_water = False
            player.thirst = min(player.max_thirst, player.thirst + 30)
            return "water"
        return None

# Obstacle class (for non-house obstacles like trees, rocks)
class Obstacle:
    def __init__(self, x, y, width, height, color=GRAY):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)

# Game class
class Game:
    def __init__(self):
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.obstacles = []
        self.houses = []
        self.generate_world()
        self.font = pygame.font.Font(None, 36)
        self.game_over = False

    def generate_world(self):
        # Create some random obstacles
        for _ in range(20):
            x = random.randint(0, SCREEN_WIDTH - TILE_SIZE)
            y = random.randint(0, SCREEN_HEIGHT - TILE_SIZE)
            width = random.randint(TILE_SIZE, TILE_SIZE * 3)
            height = random.randint(TILE_SIZE, TILE_SIZE * 3)
            self.obstacles.append(Obstacle(x, y, width, height))

        # Create houses
        for _ in range(5):
            x = random.randint(0, SCREEN_WIDTH - TILE_SIZE * 3)
            y = random.randint(0, SCREEN_HEIGHT - TILE_SIZE * 3)
            width = TILE_SIZE * 3
            height = TILE_SIZE * 3
            self.houses.append(House(x, y, width, height))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True

    def update(self):
        if self.game_over:
            return

        # Get key presses
        keys = pygame.key.get_pressed()
        dx = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        dy = keys[pygame.K_DOWN] - keys[pygame.K_UP]
        
        # Move player
        self.player.move(dx, dy, self.obstacles + [h.rect for h in self.houses])
        
        # Update needs
        self.player.update_needs()
        
        # Check for resources in houses
        for house in self.houses:
            resource = house.check_resources(self.player)
            if resource:
                if resource == "food":
                    print("Found food!")
                elif resource == "water":
                    print("Found water!")
        
        # Check game over conditions
        if self.player.hunger <= 0 or self.player.thirst <= 0:
            self.game_over = True

    def draw(self):
        screen.fill(WHITE)
        
        # Draw obstacles
        for obstacle in self.obstacles:
            obstacle.draw(screen)
        
        # Draw houses
        for house in self.houses:
            house.draw(screen)
        
        # Draw player
        self.player.draw(screen)
        
        # Draw UI
        hunger_text = self.font.render(f"Hunger: {int(self.player.hunger)}", True, BLACK)
        thirst_text = self.font.render(f"Thirst: {int(self.player.thirst)}", True, BLACK)
        screen.blit(hunger_text, (10, 10))
        screen.blit(thirst_text, (10, 50))
        
        if self.game_over:
            game_over_text = self.font.render("Game Over - You Died", True, RED)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            screen.blit(game_over_text, text_rect)
        
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()