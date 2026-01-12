import pygame
import sys
import random
import math

pygame.init()

# ===== SCREEN =====
WIDTH, HEIGHT = 640, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sờ ta điu va li")

clock = pygame.time.Clock()

# ===== HELPERS =====
def get_cell(px, py):
    if px < MAP_X or py < MAP_Y:
        return None
    if px >= MAP_X + COLS*TILE or py >= MAP_Y + ROWS*TILE:
        return None

    c = int((px - MAP_X) // TILE)
    r = int((py - MAP_Y) // TILE)

    if 0 <= r < ROWS and 0 <= c < COLS:
        return r, c
    return None

def check_block_position(r, c, state="water"):
    if farm[r][c]["state"] != state:
        return None
    
    # Kiểm tra 4 ô kề
    top = r > 0 and farm[r-1][c]["state"] == state
    bottom = r < ROWS-1 and farm[r+1][c]["state"] == state
    left = c > 0 and farm[r][c-1]["state"] == state
    right = c < COLS-1 and farm[r][c+1]["state"] == state
    
    # Nếu tất cả 4 hướng đều có water thì không phải viền
    if top and bottom and left and right:
        return None
    
    # Xác định loại viền - ƯU TIÊN GÓC TRƯỚC
    if not top and not left:
        return "corner_top_left"
    elif not top and not right:  # THÊM elif thay vì if
        return "corner_top_right"
    elif not bottom and not left:
        return "corner_bottom_left"
    elif not bottom and not right:
        return "corner_bottom_right"
    elif not top:
        return "edge_top"
    elif not bottom:
        return "edge_bottom"
    elif not left:
        return "edge_left"
    elif not right:
        return "edge_right"
    
    return "edge"

def is_area_clear(start_r, start_c, width, height, margin=2):
    """Kiểm tra vùng có margin xung quanh có nước không"""
    for r in range(start_r - margin, start_r + height + margin):
        for c in range(start_c - margin, start_c + width + margin):
            if 0 <= r < ROWS and 0 <= c < COLS:
                if farm[r][c]["state"] == "water":
                    return False
    return True

# ===== TEXTURE =====
tileset = pygame.image.load("terrain.png").convert_alpha()

TILE_WIDTH = 32
TILE_HEIGHT = 32

tiles = []

tileset_width, tileset_height = tileset.get_size()
cols = tileset_width // TILE_WIDTH
rows = tileset_height // TILE_HEIGHT

for r in range(rows):
    for c in range(cols):
        rect = pygame.Rect(c*TILE_WIDTH, r*TILE_HEIGHT, TILE_WIDTH, TILE_HEIGHT)
        tile_surf = tileset.subsurface(rect).copy()
        tiles.append(tile_surf)

# ===== MAP =====
ROWS, COLS = 40, 40
TILE = 32
MAP_X, MAP_Y = 0, 0
# GRASS = [0,1,2,3]
water_tiles = [tiles[123],tiles[124],tiles[125]]
water_border_tiles = [
                    tiles[60],tiles[61],tiles[62],
                    tiles[81],tiles[82],tiles[83],
                    tiles[102],tiles[103],tiles[104]]
wet_dirt = tiles[108]
hoeed_dirt = tiles[105]
farm = [
    [{"tile": tiles[random.choices([106,107], weights=[0.3,0.7])[0]], "state": "default", "background_tile": None,} 
     for c in range(COLS)] 
    for r in range(ROWS)
]
NUM_PONDS = 5
MIN_POND_SIZE = 3
MAX_POND_SIZE = 6

SAFE_MARGIN = 1  # số ô cách biên map

for _ in range(NUM_PONDS):
    max_attempts = 100  # tránh vòng lặp vô hạn
    placed = False
    
    for attempt in range(max_attempts):
        # vị trí trung tâm vũng nước
        center_r = random.randint(SAFE_MARGIN, ROWS - SAFE_MARGIN - 1)
        center_c = random.randint(SAFE_MARGIN, COLS - SAFE_MARGIN - 1)

        # kích thước ngẫu nhiên
        pond_w = random.randint(MIN_POND_SIZE, MAX_POND_SIZE)
        pond_h = random.randint(MIN_POND_SIZE, MAX_POND_SIZE)

        # KIỂM TRA xung quanh 2 ô có clear không
        if is_area_clear(center_r, center_c, pond_w, pond_h, margin=2):
            # điền nước
            for r in range(center_r, min(center_r + pond_h, ROWS - SAFE_MARGIN)):
                for c in range(center_c, min(center_c + pond_w, COLS - SAFE_MARGIN)):
                    farm[r][c]["tile"] = random.choice(water_tiles)
                    farm[r][c]["state"] = "water"
            placed = True
            break
    
    if not placed:
        print(f"Không thể đặt hồ thứ {_+1} sau {max_attempts} lần thử")


for r in range(ROWS):
    for c in range(COLS):
        if farm[r][c]["state"] == "water":
            position = check_block_position(r, c, "water")
            
            match position:
                case "corner_top_left":
                    if r > 0 and c > 0:
                        # CHỈ TÔ NẾU Ô ĐÓ CHƯA PHẢI NƯỚC
                        if farm[r-1][c-1]["state"] != "water":
                            farm[r-1][c-1]["background_tile"] = farm[r-1][c-1]["tile"]
                            farm[r-1][c-1]["tile"] = water_border_tiles[0]
                            farm[r-1][c-1]["state"] = "water_border"
                        if farm[r-1][c]["state"] != "water":
                            farm[r-1][c]["background_tile"] = farm[r-1][c]["tile"]
                            farm[r-1][c]["tile"] = water_border_tiles[1]
                            farm[r-1][c]["state"] = "water_border"
                        if farm[r][c-1]["state"] != "water":
                            farm[r][c-1]["background_tile"] = farm[r][c-1]["tile"]
                            farm[r][c-1]["tile"] = water_border_tiles[3]
                            farm[r][c-1]["state"] = "water_border"
                        
                case "corner_top_right":
                    if r > 0 and c < COLS - 1:
                        if farm[r-1][c+1]["state"] != "water":
                            farm[r-1][c+1]["background_tile"] = farm[r-1][c+1]["tile"]
                            farm[r-1][c+1]["tile"] = water_border_tiles[2]
                            farm[r-1][c+1]["state"] = "water_border"
                        if farm[r-1][c]["state"] != "water":
                            farm[r-1][c]["background_tile"] = farm[r-1][c]["tile"]
                            farm[r-1][c]["tile"] = water_border_tiles[1]
                            farm[r-1][c]["state"] = "water_border"
                        if farm[r][c+1]["state"] != "water":
                            farm[r][c+1]["background_tile"] = farm[r][c+1]["tile"]
                            farm[r][c+1]["tile"] = water_border_tiles[5]
                            farm[r][c+1]["state"] = "water_border"
                        
                case "corner_bottom_left":
                    if r < ROWS - 1 and c > 0:
                        if farm[r+1][c-1]["state"] != "water":
                            farm[r+1][c-1]["background_tile"] = farm[r+1][c-1]["tile"]
                            farm[r+1][c-1]["tile"] = water_border_tiles[6]
                            farm[r+1][c-1]["state"] = "water_border"
                        if farm[r+1][c]["state"] != "water":
                            farm[r+1][c]["background_tile"] = farm[r+1][c]["tile"]
                            farm[r+1][c]["tile"] = water_border_tiles[7]
                            farm[r+1][c]["state"] = "water_border"
                        if farm[r][c-1]["state"] != "water":
                            farm[r][c-1]["background_tile"] = farm[r][c-1]["tile"]
                            farm[r][c-1]["tile"] = water_border_tiles[3]
                            farm[r][c-1]["state"] = "water_border"
                        
                case "corner_bottom_right":
                    if r < ROWS - 1 and c < COLS - 1:
                        if farm[r+1][c+1]["state"] != "water":
                            farm[r+1][c+1]["background_tile"] = farm[r+1][c+1]["tile"]
                            farm[r+1][c+1]["tile"] = water_border_tiles[8]
                            farm[r+1][c+1]["state"] = "water_border"
                        if farm[r+1][c]["state"] != "water":
                            farm[r+1][c]["background_tile"] = farm[r+1][c]["tile"]
                            farm[r+1][c]["tile"] = water_border_tiles[7]
                            farm[r+1][c]["state"] = "water_border"
                        if farm[r][c+1]["state"] != "water":
                            farm[r][c+1]["background_tile"] = farm[r][c+1]["tile"]
                            farm[r][c+1]["tile"] = water_border_tiles[5]
                            farm[r][c+1]["state"] = "water_border"
                        
                case "edge_top":
                    if r > 0 and farm[r-1][c]["state"] != "water":
                        farm[r-1][c]["background_tile"] = farm[r-1][c]["tile"]
                        farm[r-1][c]["tile"] = water_border_tiles[1]
                        farm[r-1][c]["state"] = "water_border"
                        
                case "edge_bottom":
                    if r < ROWS - 1 and farm[r+1][c]["state"] != "water":
                        farm[r+1][c]["background_tile"] = farm[r+1][c]["tile"]
                        farm[r+1][c]["tile"] = water_border_tiles[7]
                        farm[r+1][c]["state"] = "water_border"
                        
                case "edge_left":
                    if c > 0 and farm[r][c-1]["state"] != "water":
                        farm[r][c-1]["background_tile"] = farm[r][c-1]["tile"]
                        farm[r][c-1]["tile"] = water_border_tiles[3]
                        farm[r][c-1]["state"] = "water_border"
                        
                case "edge_right":
                    if c < COLS - 1 and farm[r][c+1]["state"] != "water":
                        farm[r][c+1]["background_tile"] = farm[r][c+1]["tile"]
                        farm[r][c+1]["tile"] = water_border_tiles[5]
                        farm[r][c+1]["state"] = "water_border"

# ===== PLAYER =====
NORMAL_SPEED = 4
player_size = 40
player_x = COLS * TILE // 2  # bắt đầu ở giữa map
player_y = ROWS * TILE // 2
speed = 4
runSpeed = 2
breath_timer = 0

# ===== SPRITE =====
sprite_sheet = pygame.image.load("player.png").convert_alpha()
frame_width = 32
frame_height = 48
def get_frames(sheet, frame_width, frame_height):
    frames = []
    sheet_width, sheet_height = sheet.get_size()
    rows = sheet_height // frame_height
    cols = sheet_width // frame_width

    for row in range(rows):
        row_frames = []
        for col in range(cols):
            rect = pygame.Rect(col*frame_width, row*frame_height, frame_width, frame_height)
            row_frames.append(sheet.subsurface(rect))
        frames.append(row_frames)
    return frames

frames = get_frames(sprite_sheet, frame_width, frame_height)

# ===== STAMINA =====
MAX_STAMINA = 100
stamina = 100

# ===== MAIN LOOP =====
direction = 0  # 0: down, 1: left, 2: right, 3: up
frame_index = 0
frame_timer = 0
FRAME_DELAY = 8 
breath_timer = 0
BREATH_SPEED = 0.1
BREATH_HEIGHT = 0.1
while True:
    clock.tick(60)

    if stamina < MAX_STAMINA:
        stamina += 1
    # -------- EVENTS --------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_c:
                r, c = get_cell(player_x, player_y + frame_height)
                if farm[r][c]["state"] == "default":
                    farm[r][c]["tile"] = hoeed_dirt
                    farm[r][c]["state"] = "hoeed"

                elif farm[r][c]["state"] == "hoeed":
                    farm[r][c]["tile"] = wet_dirt
                    farm[r][c]["state"] = "wet"

    # -------- INPUT --------
    keys = pygame.key.get_pressed()

    # moving
    moving = False
    if keys[pygame.K_a]:
        player_x -= speed
        direction = 3
        moving = True
    if keys[pygame.K_d]:
        player_x += speed
        direction = 2
        moving = True
    if keys[pygame.K_w]:
        player_y -= speed
        direction = 1
        moving = True
    if keys[pygame.K_s]:
        player_y += speed
        direction = 0
        moving = True

    if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
        if moving == True:
            if stamina > 5:
                speed = NORMAL_SPEED + runSpeed
                stamina -= 5
            else:
                speed = NORMAL_SPEED
        else:
            speed = NORMAL_SPEED

    # animation
    if moving:
        frame_timer += 1
        if frame_timer >= FRAME_DELAY:
            frame_index = (frame_index + 1) % len(frames[direction])
            frame_timer = 0
    else:
        frame_index = 0  # đứng yên

    # -------- LIMIT PLAYER IN MAP --------
    min_x = MAP_X
    max_x = MAP_X + COLS * TILE - frame_width
    min_y = MAP_Y
    max_y = MAP_Y + ROWS * TILE - frame_height

    player_x = max(min_x, min(player_x, max_x))
    player_y = max(min_y, min(player_y, max_y))

    # -------- CAMERA --------
    camera_x = player_x - WIDTH // 2 + frame_width // 2
    camera_y = player_y - HEIGHT // 2 + frame_height // 2

    # giới hạn camera không đi ra ngoài map
    camera_x = max(0, min(camera_x, COLS * TILE - WIDTH))
    camera_y = max(0, min(camera_y, ROWS * TILE - HEIGHT))

    # -------- DRAW --------
    screen.fill((40, 140, 90))

    # draw map
    for r in range(ROWS):
        for c in range(COLS):
            tile_x = c * TILE
            tile_y = r * TILE
            screen_x = tile_x - camera_x
            screen_y = tile_y - camera_y

            if farm[r][c]["background_tile"] is not None:
                screen.blit(farm[r][c]["background_tile"], (screen_x, screen_y))

            screen.blit(farm[r][c]["tile"], (screen_x, screen_y))
            # rect = pygame.Rect(screen_x, screen_y, TILE, TILE)
            # pygame.draw.rect(screen, farm[r][c], rect)
            pygame.draw.rect(screen, (0, 0, 0), rect, 1)

    # draw player
    player_screen_x = player_x - camera_x
    player_screen_y = player_y - camera_y

    frame = frames[direction][frame_index]
    # tách nửa thân trên và nửa thân dưới
    upper_body = frame.subsurface(pygame.Rect(0, 0, frame_width, frame_height//2 + 2)).copy()
    lower_body = frame.subsurface(pygame.Rect(0, frame_height//2, frame_width, frame_height//2)).copy()

    # nhấp nhún nửa thân trên
    if not moving:
        breath_timer += BREATH_SPEED
        breath_offset = math.sin(breath_timer + math.pi) * BREATH_HEIGHT
    else:
        breath_offset = 0

    # vẽ phần chân (cố định)
    screen.blit(lower_body, (player_screen_x, player_screen_y + frame_height//2))

    # vẽ phần thân trên (nhấp nhún)
    screen.blit(upper_body, (player_screen_x, player_screen_y + breath_offset))

    # vẽ border cho player (debug)
    player_rect = pygame.Rect(player_screen_x, player_screen_y, frame_width, frame_height)
    pygame.draw.rect(screen, (255, 0, 0), player_rect, 1)

    # draw stamina bar
    bar_w = 20
    bar_h = 200
    bar_x = WIDTH - bar_w - 30
    bar_y = HEIGHT - bar_h - 30

    pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_w, bar_h))
    fill_h = int(bar_h * (stamina / MAX_STAMINA))
    pygame.draw.rect(screen, (50, 220, 80), (bar_x, bar_y + bar_h - fill_h, bar_w, fill_h))
    pygame.draw.rect(screen, (0, 0, 0), (bar_x, bar_y, bar_w, bar_h), 2)
    
    # nền stamina bar
    pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_w, bar_h))

    # lượng stamina
    fill_h = int(bar_h * (stamina / MAX_STAMINA))
    pygame.draw.rect(screen, (50, 220, 80), (bar_x, bar_y + bar_h - fill_h, bar_w, fill_h))

    # viền stamina bar
    pygame.draw.rect(screen, (0, 0, 0), (bar_x, bar_y, bar_w, bar_h), 2)

    pygame.display.flip()
