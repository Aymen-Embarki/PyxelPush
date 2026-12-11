from enum import IntEnum
import pyxel

TILE_SIZE = 16
HUD_HEIGHT = 10
SPR_PLAYER = (0, 0)
SPR_FLOOR  = (16, 0)
SPR_BOX    = (32, 0)
SPR_BOX_OK = (48, 0)
SPR_WALL   = (64, 0)
CONTROLS_HEIGHT = 30     ## height of the area at the bottom of the screen where the controls are shown

current_level = 1 # level number shown in the HUD
game_finished = False
player_step = 0


## named colors, easier to read than raw ints
class Color(IntEnum):
    BLACK = 0
    GRAY = 3
    WHITE = 7
    RED = 11
    YELLOW = 14
    LIME = 15

## Read the .txt files
def read_levels(filename):
    with open(filename) as f:            ## with open closes the file automatically. To remove: levels1/2/3 files 1/2/3 deepcopy
        blocks = f.read().strip().split("\n\n")
    return [block.splitlines() for block in blocks if block.strip()]

levels = read_levels("levels.txt")
if levels:
    max_cols = max(len(line) for lvl in levels for line in lvl)
    max_rows = max(len(lvl) for lvl in levels)
else:
    max_cols = 5
    max_rows = 5

PALETTE = [
    0x000000,
    0x262B44,  
    0x3A4466,  
    0x5A6988,  
    0x124E89,  
    0x0099DB,  
    0x2CE8F5,  
    0xFFFFFF,  
    0x68386C,  
    0xB55088,  
    0xF6757A,  
    0xA22633,  
    0x733E39,  
    0xBE4A2F,  
    0xFEE761, 
    0x63C74D,  
]


width = max_cols * TILE_SIZE
height = max_rows * TILE_SIZE + HUD_HEIGHT + CONTROLS_HEIGHT     ## + the controls area at the bottom
pyxel.init(width, height, title="Sokoban", fps=60)
pyxel.colors.from_list(PALETTE)

pyxel.images[0].load(0, 0, "assets\\player.png")
pyxel.images[0].load(16, 0, "assets\\floor.png")
pyxel.images[0].load(32, 0, "assets\\box.png")
pyxel.images[0].load(48, 0, "assets\\box_ok.png")
pyxel.images[0].load(64, 0, "assets\\wall.png")

level_map = []

## Load the levels
def load_level():
    global level_map, boxLists, player_x, player_y, player_step, game_finished
    raw = levels[current_level - 1]

    level_width = 0
    for i in range(len(raw)):
        if len(raw[i]) > level_width:
            level_width = len(raw[i])
    
    level_map = []
    boxLists = []
    for y in range(len(raw)):
        line = ""
        for x in range(len(raw[y])):
            c = raw[y][x]
            if c in "@+":
                player_x, player_y = x, y
            if c in "$*":
                boxLists.append((x, y))
            if c in "+*.":
                line += "."
            elif c == "#":
                line += "#"
            else:
                line += " "
        level_map.append(line)

    player_step = 0
    game_finished = False


## Check whether the level is completed
def is_level_complete():
    if not boxLists:
        return False
    for bx, by in boxLists:
        if level_map[by][bx] != ".":
            return False
    return True

def get_direction():
## map ZQSD and arrow keys to movement + return the direction vector
    if pyxel.btnp(pyxel.KEY_RIGHT) or pyxel.btnp(pyxel.KEY_D):
        return (1, 0)
    
    if pyxel.btnp(pyxel.KEY_LEFT) or pyxel.btnp(pyxel.KEY_Q):
        return (-1, 0)
    
    if pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.KEY_S):
        return (0, 1)
    
    if pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_Z):
        return (0, -1)
    
    return (0, 0)


def update():
    global player_x, player_y, player_step, boxLists, current_level, game_finished

    if pyxel.btnp(pyxel.KEY_ESCAPE):
        pyxel.quit()

    if pyxel.btnp(pyxel.KEY_R):
        load_level()

    if game_finished or not levels:
        return
    
    dx, dy = get_direction()                                                  ## get the requested direction vector
    if dx == 0 and dy == 0: return 
    
    nx = player_x + dx                                                      ## add it to the player's x and y (basically the tile the player wants to move to)
    ny = player_y + dy

    if ny < 0 or ny >= len(level_map) or nx < 0 or nx >= len(level_map[ny]):
        return

    if level_map[ny][nx] == "#":                                           ## if it's a wall, do nothing
        return
    elif (nx, ny) in boxLists:                                              ## if it's a box, compute the tile behind the box
        bnx = nx + dx
        bny = ny + dy
        if level_map[bny][bnx] != "#" and (bnx, bny) not in boxLists:      ## if the tile behind is neither a wall nor another box                      
            ## move the box to its new coordinates and move the player
            index = boxLists.index((nx, ny))
            boxLists[index] = (bnx, bny)
            player_x = nx
            player_y = ny
            player_step += 1
        else:
            return
    else:
        player_x = nx                                                       ## if nothing blocks the way, just move the player
        player_y = ny
        player_step += 1

    if is_level_complete():
        if current_level < len(levels):
            current_level += 1
            load_level()
        else:
            game_finished = True

def draw_hud():
                                                                      ## black bar at the top of the screen with the game info
    pyxel.rect(0, 0, width, HUD_HEIGHT, Color.BLACK)                          ## HUD background
    pyxel.text(2, 2, f"Level {current_level}/{len(levels)}", Color.WHITE)     ## the text
    pyxel.text(75, 2, f"Steps: {player_step}", Color.WHITE)

def draw_controls():
    ## show the game controls at the bottom of the screen (no accents: Pyxel's font doesn't support them)
    y = height - CONTROLS_HEIGHT + 4                                     ## top of the controls area
    pyxel.text(4, y,      "Arrows / ZQSD: move", Color.WHITE)  ## one line every 8 pixels
    pyxel.text(4, y + 8,  "R: restart level",   Color.WHITE)
    pyxel.text(4, y + 16, "ESC: quit",             Color.GRAY)

def draw_sprite(sprite, x, y, transparent=True):
    u, v = sprite
    colkey = Color.BLACK if transparent else None
    pyxel.blt(x, y, 0, u, v, TILE_SIZE, TILE_SIZE, colkey)

def draw():
    pyxel.cls(Color.BLACK)

    if not levels:
        pyxel.text(10, 10, "No levels in levels.txt", Color.RED)
        return

    if game_finished:
        text = "Well done!"
        text_x = max(0, (width - len(text) * 4) // 2)
        text_y = height // 2 - 3
        pyxel.text(text_x, text_y, text, Color.LIME)
        draw_hud()
        return

    for i in range(max_rows):
        for j in range(max_cols):
            draw_sprite(SPR_WALL, j * TILE_SIZE, i * TILE_SIZE + HUD_HEIGHT, False)
    ##\--------Detect and draw the map content (walls, boxes and targets)---------/
    for i in range(len(level_map)):
        for j in range(len(level_map[i])):
            tile_x = j * TILE_SIZE
            tile_y = i * TILE_SIZE + HUD_HEIGHT

            if level_map[i][j] == "#":
                draw_sprite(SPR_WALL, tile_x, tile_y, False)
            elif level_map[i][j] == " ":
                draw_sprite(SPR_FLOOR, tile_x, tile_y, False)
            elif level_map[i][j] == ".":
                draw_sprite(SPR_FLOOR, tile_x, tile_y, False)
                pyxel.circ(tile_x + TILE_SIZE // 2, tile_y + TILE_SIZE // 2, 3, Color.WHITE)

    for bx, by in boxLists:                             ## loop over every box coordinate
        x = bx * TILE_SIZE
        y = by * TILE_SIZE + HUD_HEIGHT
        if level_map[by][bx] == ".":                    ## green box sprite on a target, brown otherwise
            draw_sprite(SPR_BOX_OK, x, y)
        else:
            draw_sprite(SPR_BOX, x, y)
    ## draw the player sprite in its current tile
    draw_sprite(SPR_PLAYER, player_x * TILE_SIZE, player_y * TILE_SIZE + HUD_HEIGHT)
    draw_hud()                                                    ## draw the HUD last, on top of everything
    draw_controls()                                              ## controls reminder at the bottom of the screen

if levels:
    load_level()

pyxel.run(update, draw)
