from enum import IntEnum
import pyxel

TILE_SIZE = 16
HUD_HEIGHT = 10
SPR_PLAYER = (0, 0)
SPR_FLOOR  = (16, 0)
SPR_BOX    = (32, 0)
SPR_BOX_OK = (48, 0)
SPR_WALL   = (64, 0)
ZONE_COMMANDES = 30     ## hauteur de la zone ou on affiche les commandes, en bas de l'ecran

niveau_actuel = 1 #numéro du niveau affiché dans le HUD
player_step = 0


## pour facilite et rendre plus visuel les couleurs choisi (au lieu d'avoir de simple int brute)
class Color(IntEnum):
    BLACK = 0
    GRAY = 3
    WHITE = 7
    RED = 11
    YELLOW = 14
    LIME = 15

## Lire les .txt
def read_levels(fichier):
    with open(fichier) as f:            ## with open permet de fermer le fichier tout seul. A supprimer : niveaux1/2/3 fichier 1/2/3 deepcopy
        blocs = f.read().strip().split("\n\n")
    return [bloc.splitlines() for bloc in blocs if bloc.strip()]

levels = read_levels("levels.txt")
if levels:
    max_cols = max(len(ligne) for niv in levels for ligne in niv)
    max_rows = max(len(niv) for niv in levels)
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
height = max_rows * TILE_SIZE + HUD_HEIGHT + ZONE_COMMANDES     ## + la zone des commandes en bas
pyxel.init(width, height, title="Sokoban", fps=60)
pyxel.colors.from_list(PALETTE)

pyxel.images[0].load(0, 0, "player.png")
pyxel.images[0].load(16, 0, "floor.png")
pyxel.images[0].load(32, 0, "box.png")
pyxel.images[0].load(48, 0, "box_ok.png")
pyxel.images[0].load(64, 0, "wall.png")

carte_test = []

## Charger les niveaux
def charge_levels():
    global carte_test, boxLists, player_x, player_y, player_step, jeu_termine
    brut = levels[niveau_actuel - 1]

    largeur_niv = 0
    for i in range(len(brut)):
        if len(brut[i]) > largeur_niv:
            largeur_niv = len(brut[i])
    
    carte_test = []
    boxLists = []
    for y in range(len(brut)):
        ligne = ""
        for x in range(len(brut[y])):
            c = brut[y][x]
            if c in "@+":
                player_x, player_y = x, y
            if c in "$*":
                boxLists.append((x, y))
            if c in "+*.":
                ligne += "."
            elif c == "#":
                ligne += "#"
            else:
                ligne += " "
        carte_test.append(ligne)

    player_step = 0
    jeu_termine = False


## Definir la réussite du niveau
def victoire():
    if not boxLists:
        return False
    for bx, by in boxLists:
        if carte_test[by][bx] != ".":
            return False
    return True

def deplacement():
## attribution des touches zqsd et fleche directionnel pour le deplacement + retourne vecteur de direction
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
    global player_x, player_y, player_step, boxLists, niveau_actuel, jeu_termine

    if pyxel.btnp(pyxel.KEY_ESCAPE):
        pyxel.quit()

    if pyxel.btnp(pyxel.KEY_R):
        charge_levels()

    if jeu_termine or not levels:
        return
    
    dx, dy = deplacement()                                                  ## recupere le vecteur de direction souhaite
    if dx == 0 and dy == 0: return 
    
    nx = player_x + dx                                                      ## ajoute ceci a la coordone x et y du joueur (en gros c'est la case ou le joueur veux ce deplace)
    ny = player_y + dy

    if ny < 0 or ny >= len(carte_test) or nx < 0 or nx >= len(carte_test[ny]):
        return

    if carte_test[ny][nx] == "#":                                           ## si c'est un mur on fait rien
        return
    elif (nx, ny) in boxLists:                                              ## si on tombe sur une case boite, on calcule les cases derriere la boite
        bnx = nx + dx
        bny = ny + dy
        if carte_test[bny][bnx] != "#" and (bnx, bny) not in boxLists:      ## si la case derriere n'est ni un mur ni une autre boite                      
            ## on avance la boite aux nouvelles coordonnees et on avance le joueur
            index = boxLists.index((nx, ny))
            boxLists[index] = (bnx, bny)
            player_x = nx
            player_y = ny
            player_step += 1
        else:
            return
    else:
        player_x = nx                                                       ## si ya rien qui bloque, on avance simplement le joueur
        player_y = ny
        player_step += 1

    if victoire():
        if niveau_actuel < len(levels):
            niveau_actuel += 1
            charge_levels()
        else:
            jeu_termine = True

def dessiner_hud():
                                                                      ## bande noire en haut de l'ecran avec les infos du jeu
    pyxel.rect(0, 0, width, HUD_HEIGHT, Color.BLACK)                          ## le fond du HUD
    pyxel.text(2, 2, f"Niveau {niveau_actuel}/{len(levels)}", Color.WHITE)     ## le texte
    pyxel.text(75, 2, f"Steps: {player_step}", Color.WHITE)

def dessiner_commandes():
    ## affiche les touches du jeu en bas de l'ecran (pas d'accents : la police de Pyxel ne les gere pas)
    y = height - ZONE_COMMANDES + 4                                     ## haut de la zone des commandes
    pyxel.text(4, y,      "Fleches / ZQSD : se deplacer", Color.WHITE)  ## une ligne tous les 8 pixels
    pyxel.text(4, y + 8,  "R : recommencer le niveau",   Color.WHITE)
    pyxel.text(4, y + 16, "Echap : quitter",             Color.GRAY)

def dessiner_sprite(sprite, x, y, transparent=True):
    u, v = sprite
    colkey = Color.BLACK if transparent else None
    pyxel.blt(x, y, 0, u, v, TILE_SIZE, TILE_SIZE, colkey)

def draw():
    pyxel.cls(Color.BLACK)

    if not levels:
        pyxel.text(10, 10, "Aucun niveau dans levels.txt", Color.RED)
        return

    if jeu_termine:
        texte = "Bien jouer!"
        texte_x = max(0, (width - len(texte) * 4) // 2)
        texte_y = height // 2 - 3
        pyxel.text(texte_x, texte_y, texte, Color.LIME)
        dessiner_hud()
        return

    for i in range(max_rows):
        for j in range(max_cols):
            dessiner_sprite(SPR_WALL, j * TILE_SIZE, i * TILE_SIZE + HUD_HEIGHT, False)
        ##\--------Logique de detection et d'affichage du contenu de la carte (pour les murs, boites et cible)---------/
    for i in range(len(carte_test)):
        for j in range(len(carte_test[i])):
            case_x = j * TILE_SIZE
            case_y = i * TILE_SIZE + HUD_HEIGHT

            if carte_test[i][j] == "#":
                dessiner_sprite(SPR_WALL, case_x, case_y, False)
            elif carte_test[i][j] == " ":
                dessiner_sprite(SPR_FLOOR, case_x, case_y, False)
            elif carte_test[i][j] == ".":
                dessiner_sprite(SPR_FLOOR, case_x, case_y, False)
                pyxel.circ(case_x + TILE_SIZE // 2, case_y + TILE_SIZE // 2, 3, Color.WHITE)

    for bx, by in boxLists:
        x = bx * TILE_SIZE
        y = by * TILE_SIZE + HUD_HEIGHT
        if carte_test[by][bx] == ".":
            dessiner_sprite(SPR_BOX_OK, x, y)
        else:
            dessiner_sprite(SPR_BOX, x, y)
    ## dessine le carre du joueur, centre au milieu de sa case actuelle
    dessiner_sprite(SPR_PLAYER, player_x * TILE_SIZE, player_y * TILE_SIZE + HUD_HEIGHT)
    dessiner_hud()                                                    ## dessine le HUD en dernier, par-dessus tout
    dessiner_commandes()                                              ## rappel des touches en bas de l'ecran

if levels:
    charge_levels()

pyxel.run(update, draw)
