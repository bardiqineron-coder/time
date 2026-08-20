import pygame
import sys
import random

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TILE_SIZE = 32

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 100, 0)
LIGHT_BLUE = (173, 216, 230)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Fusion Explorer - Open World Crafting")
clock = pygame.time.Clock()

# Fonts
font_small = pygame.font.Font(None, 24)
font_medium = pygame.font.Font(None, 32)
font_large = pygame.font.Font(None, 48)

# Item definitions
ITEMS = {
    'wood': {'name': 'Wood', 'color': BROWN, 'symbol': '🌳'},
    'stone': {'name': 'Stone', 'color': GRAY, 'symbol': '🪨'},
    'leaf': {'name': 'Leaf', 'color': GREEN, 'symbol': '🍃'},
    'flower': {'name': 'Flower', 'color': YELLOW, 'symbol': '🌸'},
    'berry': {'name': 'Berry', 'color': RED, 'symbol': '🍓'},
    'mushroom': {'name': 'Mushroom', 'color': PURPLE, 'symbol': '🍄'},
    'feather': {'name': 'Feather', 'color': WHITE, 'symbol': '🪶'},
    'bone': {'name': 'Bone', 'color': WHITE, 'symbol': '🦴'},
    'clay': {'name': 'Clay', 'color': ORANGE, 'symbol': '🏺'},
    'herb': {'name': 'Herb', 'color': DARK_GREEN, 'symbol': '🌿'},
}

# Fusion recipes: (item1, item2) -> result_item
FUSION_RECIPES = {
    ('wood', 'stone'): 'axe',
    ('wood', 'leaf'): 'branch', 
    ('stone', 'leaf'): 'knife',
    ('berry', 'herb'): 'potion',
    ('mushroom', 'herb'): 'medicine',
    ('feather', 'bone'): 'arrow',
    ('wood', 'flower'): 'bow',
    ('stone', 'flower'): 'jewelry',
    ('clay', 'berry'): 'jam',
    ('wood', 'clay'): 'fence',
    ('axe', 'wood'): 'plank',
    ('knife', 'leaf'): 'bandage',
    ('potion', 'medicine'): 'elixir',
}

# Add results to ITEMS
ITEM_RESULTS = {
    'axe': {'name': 'Axe', 'color': GRAY, 'symbol': '🪓'},
    'branch': {'name': 'Branch', 'color': BROWN, 'symbol': '🌿'},
    'knife': {'name': 'Knife', 'color': GRAY, 'symbol': '🔪'},
    'potion': {'name': 'Potion', 'color': BLUE, 'symbol': '🧪'},
    'medicine': {'name': 'Medicine', 'color': RED, 'symbol': '💊'},
    'arrow': {'name': 'Arrow', 'color': BROWN, 'symbol': '➡️'},
    'bow': {'name': 'Bow', 'color': BROWN, 'symbol': '🏹'},
    'jewelry': {'name': 'Jewelry', 'color': YELLOW, 'symbol': '💎'},
    'jam': {'name': 'Jam', 'color': RED, 'symbol': '🍯'},
    'fence': {'name': 'Fence', 'color': BROWN, 'symbol': '🟫'},
    'plank': {'name': 'Plank', 'color': BROWN, 'symbol': '🪵'},
    'bandage': {'name': 'Bandage', 'color': WHITE, 'symbol': '🩹'},
    'elixir': {'name': 'Elixir', 'color': PURPLE, 'symbol': '🧪'},
}

# Merge ITEM_RESULTS into ITEMS
ITEMS.update(ITEM_RESULTS)

class Player:
    def __init__(self, x, y):
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        self.width = TILE_SIZE
        self.height = TILE_SIZE
        self.speed = 4
        self.inventory = {}
        self.max_inventory_size = 20
        self.selected_item = None
        self.fusion_menu_open = False
        
    def add_item(self, item_name, quantity=1):
        if item_name in self.inventory:
            self.inventory[item_name] += quantity
        else:
            if len(self.inventory) < self.max_inventory_size:
                self.inventory[item_name] = quantity
            else:
                return False  # Inventory full
        return True
    
    def remove_item(self, item_name, quantity=1):
        if item_name in self.inventory and self.inventory[item_name] >= quantity:
            self.inventory[item_name] -= quantity
            if self.inventory[item_name] == 0:
                del self.inventory[item_name]
            return True
        return False
    
    def can_fuse(self, item1, item2):
        # Check if we have both items
        if item1 not in self.inventory or item2 not in self.inventory:
            return False
        
        # Check quantities (need at least 1 of each)
        if self.inventory[item1] < 1 or self.inventory[item2] < 1:
            return False
            
        # Check if fusion recipe exists
        key1 = (item1, item2)
        key2 = (item2, item1)  # Order shouldn't matter
        return key1 in FUSION_RECIPES or key2 in FUSION_RECIPES
    
    def fuse_items(self, item1, item2):
        if not self.can_fuse(item1, item2):
            return None
            
        # Determine the result
        key1 = (item1, item2)
        key2 = (item2, item1)
        if key1 in FUSION_RECIPES:
            result = FUSION_RECIPES[key1]
        else:
            result = FUSION_RECIPES[key2]
        
        # Remove ingredients
        self.remove_item(item1, 1)
        self.remove_item(item2, 1)
        
        # Add result
        self.add_item(result, 1)
        
        return result
    
    def move(self, dx, dy, blocked_tiles):
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        # Create player rectangle for collision detection
        player_rect = pygame.Rect(new_x, new_y, self.width, self.height)
        
        # Check collisions
        for tile in blocked_tiles:
            if player_rect.colliderect(tile['rect']):
                return False
        
        self.x = new_x
        self.y = new_y
        return True
    
    def draw(self, screen):
        # Draw player as a simple character
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))
        # Draw eyes
        pygame.draw.circle(screen, WHITE, (self.x + 8, self.y + 8), 2)
        pygame.draw.circle(screen, WHITE, (self.x + 24, self.y + 8), 2)
        pygame.draw.circle(screen, BLACK, (self.x + 8, self.y + 8), 1)
        pygame.draw.circle(screen, BLACK, (self.x + 24, self.y + 8), 1)
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Tile:
    def __init__(self, x, y, tile_type):
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        self.width = TILE_SIZE
        self.height = TILE_SIZE
        self.tile_type = tile_type
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.item = None
        self.spawn_item()
    
    def spawn_item(self):
        # Different tile types have different item spawn chances
        spawn_chances = {
            'grass': [('leaf', 0.3), ('flower', 0.1), ('herb', 0.05)],
            'forest': [('wood', 0.4), ('leaf', 0.2), ('mushroom', 0.1)],
            'mountain': [('stone', 0.5), ('bone', 0.1), ('clay', 0.05)],
            'water': [('berry', 0.2), ('flower', 0.1)],
            'dirt': [('clay', 0.3), ('herb', 0.1)],
            'path': [],  # No items on path
        }
        
        chances = spawn_chances.get(self.tile_type, [])
        for item, chance in chances:
            if random.random() < chance:
                self.item = item
                break
    
    def draw(self, screen):
        # Draw tile based on type
        color_map = {
            'grass': GREEN,
            'forest': DARK_GREEN,
            'mountain': GRAY,
            'water': BLUE,
            'dirt': BROWN,
            'path': (200, 200, 150),
        }
        
        color = color_map.get(self.tile_type, WHITE)
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 1)  # Border
        
        # Draw item if present
        if self.item and self.item in ITEMS:
            item_info = ITEMS[self.item]
            # Draw symbol or colored circle
            pygame.draw.circle(screen, item_info['color'], 
                             (self.x + self.width//2, self.y + self.height//2), 
                             min(self.width, self.height)//3)

class World:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.tiles = []
        self.generate_world()
    
    def generate_world(self):
        # Generate a simple world with different biomes
        for y in range(self.height):
            row = []
            for x in range(self.width):
                # Determine tile type based on position (simple biome generation)
                if y < self.height * 0.2:
                    tile_type = 'water'  # Top is water
                elif y < self.height * 0.4:
                    if x < self.width * 0.3 or x > self.width * 0.7:
                        tile_type = 'mountain'
                    else:
                        tile_type = 'grass'
                elif y < self.height * 0.6:
                    if random.random() < 0.3:
                        tile_type = 'forest'
                    else:
                        tile_type = 'grass'
                elif y < self.height * 0.8:
                    if random.random() < 0.2:
                        tile_type = 'mountain'
                    else:
                        tile_type = 'dirt'
                else:
                    tile_type = 'grass'  # Bottom is grass
                
                # Add some paths
                if random.random() < 0.05:
                    tile_type = 'path'
                
                row.append(Tile(x, y, tile_type))
            self.tiles.append(row)
    
    def get_tile_at(self, x, y):
        # Convert pixel coordinates to tile coordinates
        tile_x = x // TILE_SIZE
        tile_y = y // TILE_SIZE
        if 0 <= tile_x < self.width and 0 <= tile_y < self.height:
            return self.tiles[tile_y][tile_x]
        return None
    
    def get_blocked_tiles(self):
        # Return tiles that block movement (water and mountains for simplicity)
        blocked = []
        for row in self.tiles:
            for tile in row:
                if tile.tile_type in ['water', 'mountain']:
                    blocked.append(tile)
        return blocked
    
    def draw(self, screen):
        for row in self.tiles:
            for tile in row:
                tile.draw(screen)

class FusionExplorer:
    def __init__(self):
        self.world = World(32, 24)  # 32x24 tiles
        self.player = Player(self.world.width // 2, self.world.height // 2)
        self.show_inventory = False
        self.show_fusion_menu = False
        self.fusion_selection = []  # Items selected for fusion
        self.message = ""
        self.message_timer = 0
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.show_inventory = False
                    self.show_fusion_menu = False
                    self.fusion_selection = []
                elif event.key == pygame.K_i:
                    self.show_inventory = not self.show_inventory
                    if self.show_inventory:
                        self.show_fusion_menu = False
                elif event.key == pygame.K_f:
                    self.show_fusion_menu = not self.show_fusion_menu
                    if self.show_fusion_menu:
                        self.show_inventory = False
                elif event.key == pygame.K_c and self.show_fusion_menu:
                    if len(self.fusion_selection) == 2:
                        result = self.player.fuse_items(self.fusion_selection[0], self.fusion_selection[1])
                        if result:
                            self.message = f"Fused {self.fusion_selection[0]} + {self.fusion_selection[1]} = {result}!"
                            self.message_timer = 180  # 3 seconds at 60 FPS
                        else:
                            self.message = "Fusion failed!"
                            self.message_timer = 180
                        self.fusion_selection = []
                    else:
                        self.message = "Select 2 items to fuse!"
                        self.message_timer = 180
                elif event.key == pygame.K_x and self.show_fusion_menu:
                    self.fusion_selection = []
                    self.message = "Selection cleared"
                    self.message_timer = 120
        
        # Handle continuous key presses for movement
        keys = pygame.key.get_pressed()
        dx = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        dy = keys[pygame.K_DOWN] - keys[pygame.K_UP]
        
        if dx != 0 or dy != 0:
            blocked_tiles = self.world.get_blocked_tiles()
            self.player.move(dx, dy, blocked_tiles)
            
            # Check for item collection
            player_rect = self.player.get_rect()
            player_tile_x = self.player.x // TILE_SIZE
            player_tile_y = self.player.y // TILE_SIZE
            
            if (0 <= player_tile_x < self.world.width and 
                0 <= player_tile_y < self.world.height):
                tile = self.world.tiles[player_tile_y][player_tile_x]
                if tile.item and tile.item in ITEMS:
                    if self.player.add_item(tile.item):
                        self.message = f"Collected {ITEMS[tile.item]['name']}!"
                        self.message_timer = 120
                        tile.item = None  # Remove item from tile
                    else:
                        self.message = "Inventory full!"
                        self.message_timer = 120
        
        return True
    
    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer == 0:
                self.message = ""
    
    def draw(self):
        self.world.draw(screen)
        self.player.draw(screen)
        
        # Draw UI elements
        self.draw_ui()
        
        # Draw message
        if self.message:
            text_surface = font_medium.render(self.message, True, BLACK)
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 50))
            # Background for readability
            bg_rect = text_rect.inflate(20, 10)
            pygame.draw.rect(screen, WHITE, bg_rect)
            pygame.draw.rect(screen, BLACK, bg_rect, 2)
            screen.blit(text_surface, text_rect)
        
        pygame.display.flip()
    
    def draw_ui(self):
        # Draw inventory button
        inv_color = GREEN if self.show_inventory else WHITE
        pygame.draw.rect(screen, inv_color, (10, 10, 100, 30))
        pygame.draw.rect(screen, BLACK, (10, 10, 100, 30), 2)
        inv_text = font_small.render("Inventory (I)", True, BLACK)
        screen.blit(inv_text, (20, 20))
        
        # Draw fusion button
        fusion_color = GREEN if self.show_fusion_menu else WHITE
        pygame.draw.rect(screen, fusion_color, (120, 10, 100, 30))
        pygame.draw.rect(screen, BLACK, (120, 10, 100, 30), 2)
        fusion_text = font_small.render("Fusion (F)", True, BLACK)
        screen.blit(fusion_text, (130, 20))
        
        # Draw inventory if open
        if self.show_inventory:
            self.draw_inventory()
        
        # Draw fusion menu if open
        if self.show_fusion_menu:
            self.draw_fusion_menu()
    
    def draw_inventory(self):
        # Inventory panel
        panel_width = 300
        panel_height = 400
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2
        
        pygame.draw.rect(screen, WHITE, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, BLACK, (panel_x, panel_y, panel_width, panel_height), 3)
        
        # Title
        title_text = font_large.render("Inventory", True, BLACK)
        title_rect = title_text.get_rect(center=(panel_x + panel_width//2, panel_y + 40))
        screen.blit(title_text, title_rect)
        
        # Inventory items
        y_offset = 80
        for item_name, quantity in self.player.inventory.items():
            if item_name in ITEMS:
                item_info = ITEMS[item_name]
                # Item box
                item_x = panel_x + 20
                item_y = panel_y + y_offset
                item_size = 40
                
                pygame.draw.rect(screen, item_info['color'], 
                               (item_x, item_y, item_size, item_size))
                pygame.draw.rect(screen, BLACK, 
                               (item_x, item_y, item_size, item_size), 2)
                
                # Item name and quantity
                text_y = item_y + item_size + 5
                name_text = font_small.render(f"{item_info['name']}", True, BLACK)
                qty_text = font_small.render(f"x{quantity}", True, BLACK)
                screen.blit(name_text, (item_x + item_size + 10, text_y))
                screen.blit(qty_text, (item_x + item_size + 10, text_y + 20))
                
                y_offset += 80
                if y_offset > panel_height - 100:
                    break
        
        # Instructions
        instr_text = font_small.render("Click items to select for fusion (F)", True, BLACK)
        screen.blit(instr_text, (panel_x + 20, panel_y + panel_height - 30))
    
    def draw_fusion_menu(self):
        # Fusion panel
        panel_width = 400
        panel_height = 500
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2
        
        pygame.draw.rect(screen, WHITE, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, BLACK, (panel_x, panel_y, panel_width, panel_height), 3)
        
        # Title
        title_text = font_large.render("Fusion Crafting", True, BLACK)
        title_rect = title_text.get_rect(center=(panel_x + panel_width//2, panel_y + 40))
        screen.blit(title_text, title_rect)
        
        # Available items for selection
        y_offset = 80
        item_size = 50
        cols = 4
        start_x = panel_x + 20
        
        for i, (item_name, quantity) in enumerate(self.player.inventory.items()):
            if quantity > 0 and item_name in ITEMS:
                item_info = ITEMS[item_name]
                col = i % cols
                row = i // cols
                item_x = start_x + col * (item_size + 20)
                item_y = panel_y + y_offset + row * (item_size + 20)
                
                # Item box
                color = item_info['color']
                if item_name in self.fusion_selection:
                    # Highlight selected items
                    color = tuple(min(255, c + 50) for c in color)
                
                pygame.draw.rect(screen, color, 
                               (item_x, item_y, item_size, item_size))
                pygame.draw.rect(screen, BLACK, 
                               (item_x, item_y, item_size, item_size), 2)
                
                # Item name and quantity
                text_y = item_y + item_size + 5
                name_text = font_small.render(f"{item_info['name']}", True, BLACK)
                qty_text = font_small.render(f"x{quantity}", True, BLACK)
                screen.blit(name_text, (item_x, text_y))
                screen.blit(qty_text, (item_x, text_y + 15))
        
        # Selected items display
        selected_y = panel_y + panel_height - 120
        if len(self.fusion_selection) > 0:
            selected_text = font_medium.render("Selected for fusion:", True, BLACK)
            screen.blit(selected_text, (panel_x + 20, selected_y))
            
            for i, item_name in enumerate(self.fusion_selection):
                if item_name in ITEMS:
                    item_info = ITEMS[item_name]
                    item_x = panel_x + 200 + i * 80
                    item_y = selected_y + 20
                    
                    pygame.draw.rect(screen, item_info['color'], 
                                   (item_x, item_y, 60, 60))
                    pygame.draw.rect(screen, BLACK, 
                                   (item_x, item_y, 60, 60), 2)
                    
                    name_text = font_small.render(item_info['name'], True, BLACK)
                    text_rect = name_text.get_rect(center=(item_x + 30, item_y + 70))
                    screen.blit(name_text, text_rect)
        else:
            none_text = font_medium.render("Select 2 items", True, GRAY)
            screen.blit(none_text, (panel_x + 20, selected_y))
        
        # Instructions
        instr_texts = [
            "Click items to select/deselect (max 2)",
            "C: Fuse selected items",
            "X: Clear selection",
            "ESC: Close menu"
        ]
        for i, text in enumerate(instr_texts):
            instr_surface = font_small.render(text, True, BLACK)
            screen.blit(instr_surface, (panel_x + 20, panel_y + panel_height - 60 + i * 20))
        
        # Show possible fusion result
        if len(self.fusion_selection) == 2:
            item1, item2 = self.fusion_selection
            if self.player.can_fuse(item1, item2):
                # Determine result
                key1 = (item1, item2)
                key2 = (item2, item1)
                if key1 in FUSION_RECIPES:
                    result = FUSION_RECIPES[key1]
                else:
                    result = FUSION_RECIPES[key2]
                
                if result in ITEMS:
                    result_info = ITEMS[result]
                    result_text = font_medium.render(f"→ {result_info['name']}", True, GREEN)
                    screen.blit(result_text, (panel_x + panel_width//2 - 30, panel_y + panel_height - 90))

def main():
    game = FusionExplorer()
    running = True
    
    while running:
        running = game.handle_events()
        game.update()
        game.draw()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()