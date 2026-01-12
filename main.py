import pygame
import sys
import random

pygame.init()

# ===== SCREEN =====
WIDTH, HEIGHT = 640, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sờ ta điu va li")

clock = pygame.time.Clock()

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
farm = [[{"tile": random.choice(tiles[105:108]), "state": "default"} for c in range(COLS)] for r in range(ROWS)]

wet_dirt = tiles[106]

# ===== PLAYER =====
NORMAL_SPEED = 4
player_size = 40
player_x = COLS * TILE // 2  # bắt đầu ở giữa map
player_y = ROWS * TILE // 2
speed = 4
runSpeed = 2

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

# ===== STAMINA =====
MAX_STAMINA = 100
stamina = 100

# ===== MAIN LOOP =====
direction = 0  # 0: down, 1: left, 2: right, 3: up
frame_index = 0
frame_timer = 0
FRAME_DELAY = 8 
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
                farm[r][c]["tile"] = wet_dirt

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
            screen.blit(farm[r][c]["tile"], (screen_x, screen_y))
            # rect = pygame.Rect(screen_x, screen_y, TILE, TILE)
            # pygame.draw.rect(screen, farm[r][c], rect)
            pygame.draw.rect(screen, (0, 0, 0), rect, 1)

    # draw player
    player_screen_x = player_x - camera_x
    player_screen_y = player_y - camera_y
    screen.blit(frames[direction][frame_index], (player_screen_x, player_screen_y))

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
