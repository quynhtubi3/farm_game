import pygame
import sys
import random
import math
import json
import os

pygame.init()

# ===== SOUND =====
pygame.mixer.init()
step_sound = pygame.mixer.Sound("./wav/footstep.wav")
step_sound.set_volume(1)

pygame.mixer.music.load("./mp3/theme.mp3")
pygame.mixer.music.set_volume(0.05)
pygame.mixer.music.play(-1) 

# ===== UI =====
ui_font = pygame.font.Font(None, 20)

# ===== TOOLS =====
tools = ["hoe", "watering_can"]
selected_tool = 0

# ===== SCREEN =====
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sờ ta điu va li")

clock = pygame.time.Clock()
isNeedNewMap = True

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

cantMoveBlocks = ["water", "water_border", "tree-bottom"]
def can_move_to(px, py):
    global cantMoveBlocks
    foot_x = px + frame_width // 2
    foot_y = py + frame_height - 4

    cell = get_cell(foot_x, foot_y)
    if cell is None:
        return False

    r, c = cell
    return farm[r][c]["state"] not in cantMoveBlocks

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
    for r in range(start_r - margin, start_r + height + margin):
        for c in range(start_c - margin, start_c + width + margin):
            if 0 <= r < ROWS and 0 <= c < COLS:
                if farm[r][c]["state"] == "water":
                    return False
                if abs(r - ROWS // 2) <= 3 and abs(c - COLS // 2) <= 3:
                    return False
    return True

def save_map(filename="save.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(farm, f)
    print("Saved!")

def load_map(filename="save.json"):
    global farm
    global isNeedNewMap

    try:
        if not os.path.exists(filename):
            print("Chưa có file save, dùng map mặc định.")
            return False

        with open(filename, "r", encoding="utf-8") as f:
            farm = json.load(f)
        isNeedNewMap = False

        print("Load map thành công!")
        return True

    except json.JSONDecodeError:
        print("File save bị hỏng (JSON lỗi) 😭")
        return False

    except Exception as e:
        print("Lỗi khi load map:", e)
        return False

# ===== TEXTURE =====
tileset = pygame.image.load("./png/terrain.png").convert_alpha()
treetileset = pygame.image.load("./png/tree.png").convert_alpha()

TILE_WIDTH = 32
TILE_HEIGHT = 32

tiles = []
treetiles = []

tileset_width, tileset_height = tileset.get_size()
cols = tileset_width // TILE_WIDTH
rows = tileset_height // TILE_HEIGHT

for r in range(rows):
    for c in range(cols):
        rect = pygame.Rect(c*TILE_WIDTH, r*TILE_HEIGHT, TILE_WIDTH, TILE_HEIGHT)
        tile_surf = tileset.subsurface(rect).copy()
        tiles.append(tile_surf)

tileset_width, tileset_height = treetileset.get_size()
cols = tileset_width // TILE_WIDTH
rows = tileset_height // TILE_HEIGHT

for r in range(rows):
    for c in range(cols):
        rect = pygame.Rect(c*TILE_WIDTH, r*TILE_HEIGHT, TILE_WIDTH, TILE_HEIGHT)
        tile_surf = treetileset.subsurface(rect).copy()
        treetiles.append(tile_surf)
# ===== MAP =====
load_map()
ROWS, COLS = 60, 60
TILE = 32
MAP_X, MAP_Y = 0, 0
# GRASS = [0,1,2,3]
dirt_tiles = [232,233]
water_tiles = [82]
water_border_tiles = [
    60,61,62,
    81,82,83,
    102,103,104
]
oak_tree = [
    121,122,123,
    134,135,136,
    147,148,149,
    160,161,162
]
pine_tree = [
    124,125,126,
    137,138,139,
    150,151,152,
    163,164,165
]
wet_dirt = 108
hoeed_dirt = 105
if isNeedNewMap == True:
    farm = [
        [{"tile": random.choices(dirt_tiles, weights=[0.5,0.5])[0], "state": "default", "background_tile": None,} 
        for c in range(COLS)] 
        for r in range(ROWS)
    ]
    NUM_PONDS = 8
    MIN_POND_SIZE = 6
    MAX_POND_SIZE = 15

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

            # KIỂM TRA xung quanh 2 ô có clear không (dùng hộp chứa làm ước lượng)
            if is_area_clear(center_r, center_c, pond_w, pond_h, margin=2):
                # Tạo hình ngẫu nhiên: mở rộng từ tâm thành blob
                target_area = int(pond_w * pond_h * random.uniform(0.5, 1.0))
                target_area = max(target_area, MIN_POND_SIZE)

                cells = set()
                cells.add((center_r, center_c))
                attempts2 = 0
                # mở rộng bằng cách chọn ngẫu nhiên ô hiện có và thêm ô láng giềng
                while len(cells) < target_area and attempts2 < target_area * 8:
                    r0, c0 = random.choice(list(cells))
                    dr, dc = random.choice([(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)])
                    nr, nc = r0 + dr, c0 + dc
                    if SAFE_MARGIN <= nr < ROWS - SAFE_MARGIN and SAFE_MARGIN <= nc < COLS - SAFE_MARGIN:
                        cells.add((nr, nc))
                    attempts2 += 1

                for (rr, cc) in cells:
                    farm[rr][cc]["tile"] = random.choice(water_tiles)
                    farm[rr][cc]["state"] = "water"

                placed = True
                break
        
        if not placed:
            print(f"Không thể đặt hồ thứ {_+1} sau {max_attempts} lần thử")
    # Sau khi đặt các hồ ban đầu, làm mượt các bờ để trông tự nhiên hơn
    SMOOTH_ITER = 3
    for _s in range(SMOOTH_ITER):
        new_states = [[farm[r][c]["state"] for c in range(COLS)] for r in range(ROWS)]
        for r in range(ROWS):
            for c in range(COLS):
                # đếm ô nước quanh (8-neighbors)
                count = 0
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        rr = r + dr
                        cc = c + dc
                        if 0 <= rr < ROWS and 0 <= cc < COLS:
                            if farm[rr][cc]["state"] == "water":
                                count += 1

                if farm[r][c]["state"] == "water":
                    # nếu ô nước ít bạn bè quá, biến thành đất
                    if count < 3:
                        new_states[r][c] = "default"
                else:
                    # nếu ô đất có nhiều ô nước quanh, biến thành nước
                    if count > 4:
                        new_states[r][c] = "water"

        # áp dụng trạng thái mới và cập nhật tile
        for r in range(ROWS):
            for c in range(COLS):
                if new_states[r][c] == "water" and farm[r][c]["state"] != "water":
                    farm[r][c]["state"] = "water"
                    farm[r][c]["tile"] = random.choice(water_tiles)
                elif new_states[r][c] != "water" and farm[r][c]["state"] == "water":
                    farm[r][c]["state"] = "default"
                    farm[r][c]["tile"] = random.choices(dirt_tiles, weights=[0.5,0.5])[0]

    for r in range(ROWS):
        for c in range(COLS):
            if farm[r][c]["state"] == "water":
                position = check_block_position(r, c, "water")
                
                match position:
                    case "corner_top_left":
                        if r > 0 and c > 0:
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
    save_map()

    # ===== PLACE TREES =====
    TREE_W = 3
    TREE_H = 4
    NUM_TREES = 40
    for _t in range(NUM_TREES):
        placed = False
        attempts = 0
        while not placed and attempts < 200:
            attempts += 1
            top_r = random.randint(SAFE_MARGIN, ROWS - SAFE_MARGIN - TREE_H)
            left_c = random.randint(SAFE_MARGIN, COLS - SAFE_MARGIN - TREE_W)

            # kiểm tra khu vực rỗng (không phải nước, không gần trung tâm)
            if not is_area_clear(top_r, left_c, TREE_W, TREE_H, margin=1):
                continue

            # kiểm tra ô đã trống (default)
            ok = True
            for dy in range(TREE_H):
                for dx in range(TREE_W):
                    if farm[top_r+dy][left_c+dx]["state"] != "default":
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                continue

            # chọn loại cây
            tree_choice = random.choice(("oak", "pine"))
            tileset_list = oak_tree if tree_choice == "oak" else pine_tree

            # đặt cây (ghi background rồi tile)
            for dy in range(TREE_H):
                for dx in range(TREE_W):
                    rr = top_r + dy
                    cc = left_c + dx
                    farm[rr][cc]["background_tile"] = farm[rr][cc]["tile"]
                    idx = tileset_list[dy * TREE_W + dx]
                    farm[rr][cc]["tile"] = idx
                    if dy == TREE_H - 1:
                        farm[rr][cc]["state"] = "tree-bottom"
                    else:
                        farm[rr][cc]["state"] = "tree"

            placed = True

# ===== PLAYER =====
NORMAL_SPEED = 3
player_size = 40
player_x = COLS * TILE // 2  # bắt đầu ở giữa map
player_y = ROWS * TILE // 2
speed = 3
runSpeed = 2
breath_timer = 0

# ===== SPRITE =====
sprite_sheet = pygame.image.load("./png/player.png").convert_alpha()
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
            save_map()
            pygame.quit()
            sys.exit()

        # tool selection: numbers and mouse wheel
        if event.type == pygame.KEYDOWN:
            # chọn bằng phím số (1..9)
            if pygame.K_1 <= event.key <= pygame.K_9:
                idx = event.key - pygame.K_1
                if idx < len(tools):
                    selected_tool = idx

            if event.key == pygame.K_c:
                cell = get_cell(player_x, player_y + frame_height)
                if cell is not None:
                    r, c = cell
                    tool = tools[selected_tool]
                    if tool == "hoe":
                        if farm[r][c]["state"] == "default":
                            farm[r][c]["tile"] = hoeed_dirt
                            farm[r][c]["state"] = "hoeed"
                        elif farm[r][c]["state"] == "hoeed":
                            farm[r][c]["tile"] = wet_dirt
                            farm[r][c]["state"] = "wet"

                    elif tool == "watering_can":
                        # tưới: biến đất đã cuốc hoặc đất thường thành ẩm
                        if farm[r][c]["state"] in ("hoeed"):
                            farm[r][c]["tile"] = wet_dirt
                            farm[r][c]["state"] = "wet"

        # cuộn chuột (pygame 2 has MOUSEWHEEL event) or legacy mousebutton 4/5
        if event.type == pygame.MOUSEWHEEL:
            # event.y: positive khi cuộn lên
            selected_tool = (selected_tool - event.y) % len(tools)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 4:  # wheel up
                selected_tool = (selected_tool - 1) % len(tools)
            elif event.button == 5:  # wheel down
                selected_tool = (selected_tool + 1) % len(tools)

    # -------- INPUT --------
    keys = pygame.key.get_pressed()

    # moving
    new_x = player_x
    new_y = player_y
    moving = False
    if keys[pygame.K_a]:
        new_x -= speed
        direction = 3
        moving = True
    if keys[pygame.K_d]:
        new_x += speed
        direction = 2
        moving = True
    if keys[pygame.K_w]:
        new_y -= speed
        direction = 1
        moving = True
    if keys[pygame.K_s]:
        new_y += speed
        direction = 0
        moving = True

    # chỉ update nếu không đạp xuống nước
    if can_move_to(new_x, new_y):
        player_x = new_x
        player_y = new_y
    else:
        moving = False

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
        if not pygame.mixer.get_busy():
            step_sound.play(-1)
    else:
        frame_index = 0  # đứng yên
        step_sound.stop()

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
                screen.blit(tiles[farm[r][c]["background_tile"]], (screen_x, screen_y))

            if farm[r][c]["state"] == "tree-bottom" or farm[r][c]["state"] == "tree":
                screen.blit(treetiles[farm[r][c]["tile"]], (screen_x, screen_y))
            else:
                screen.blit(tiles[farm[r][c]["tile"]], (screen_x, screen_y))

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

    # draw tree
    for r in range(ROWS):
        for c in range(COLS):
            tile_x = c * TILE
            tile_y = r * TILE
            screen_x = tile_x - camera_x
            screen_y = tile_y - camera_y
            if farm[r][c]["state"] == "tree":
                screen.blit(treetiles[farm[r][c]["tile"]], (screen_x, screen_y))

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
    
    # nền stamina bar
    pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_w, bar_h))

    # lượng stamina
    fill_h = int(bar_h * (stamina / MAX_STAMINA))
    pygame.draw.rect(screen, (50, 220, 80), (bar_x, bar_y + bar_h - fill_h, bar_w, fill_h))

    # viền stamina bar
    pygame.draw.rect(screen, (0, 0, 0), (bar_x, bar_y, bar_w, bar_h), 2)

    # ===== TOOLBAR =====
    toolbar_x = 30
    toolbar_y = HEIGHT - 80
    slot_w = 64
    slot_h = 64
    padding = 10
    for i, t in enumerate(tools):
        x = toolbar_x + i * (slot_w + padding)
        y = toolbar_y
        # highlight selected
        if i == selected_tool:
            pygame.draw.rect(screen, (255, 220, 120), (x-2, y-2, slot_w+4, slot_h+4))
        pygame.draw.rect(screen, (200, 200, 200), (x, y, slot_w, slot_h))
        # simple icon: text
        label = "Hoe" if t == "hoe" else "Water"
        text = ui_font.render(f"{i+1}. {label}", True, (10, 10, 10))
        screen.blit(text, (x+6, y+6))

    pygame.display.flip()
