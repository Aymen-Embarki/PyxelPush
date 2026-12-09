from enum import IntEnum
import pyxel

TILE_SIZE = 16
HUD_HEIGHT = 10

player_x = 1
player_y = 2
boxLists = [(2, 2)]
niveau_actuel = 1 #numéro du niveau affiché dans le HUD
player_step = 0
game_finished = False

## pour facilite et rendre plus visuel les couleurs choisi (au lieu d'avoir de simple int brute)
class Color(IntEnum):
    RED = 8
    GREEN = 3
    BLACK = 0
    NAVY = 1
    PURPLE = 2
    BROWN = 4
    DARK_BLUE = 5
    LIGHT_BLUE = 6
    WHITE = 7
    ORANGE = 9
    YELLOW = 10
    LIME = 11
    CYAN = 12
    GRAY = 13
    PINK = 14
    PEACH = 15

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

Zone_bouton = 40 # hauteur de la zone des flèches directionnelles
Taille_bouton = 12 # taille d'un bouton directionnel

width = max_cols * TILE_SIZE
height = max_rows * TILE_SIZE + HUD_HEIGHT + Zone_bouton     ## Zone des fleches en bas
pyxel.init(width, height, title="Sokoban", fps=60)
pyxel.mouse(True) # affiche le curseur de la souris
cx = width // 2 # milieu de l'écran en x
y0 = height - Zone_bouton + 4 # Zone des boutons se situant en bas de l'écran
bouton_haut   = (cx - 6,  y0)
bouton_gauche = (cx - 20, y0 + 14)
bouton_bas    = (cx - 6,  y0 + 14)
bouton_droite = (cx + 8,  y0 + 14)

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

## vrai si on vient de cliquer ET que la souris est a l'interieur du bouton
def clic_bouton(bouton):
    x, y = bouton
    return (pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT)
            and x <= pyxel.mouse_x < x + Taille_bouton
            and y <= pyxel.mouse_y < y + Taille_bouton)

def deplacement():
## attribution des touches zqsd et fleche directionnel pour le deplacement + retourne vecteur de direction
    if pyxel.btnp(pyxel.KEY_RIGHT) or pyxel.btnp(pyxel.KEY_D) or clic_bouton(bouton_droite):
        return (1, 0)
    
    if pyxel.btnp(pyxel.KEY_LEFT) or pyxel.btnp(pyxel.KEY_Q) or clic_bouton(bouton_gauche):
        return (-1, 0)
    
    if pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.KEY_S) or clic_bouton(bouton_bas):
        return (0, 1)
    
    if pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.KEY_Z) or clic_bouton(bouton_haut):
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

## dessine les 4 fleches : un contour gris + un triangle blanc qui pointe dans la direction
def dessiner_boutons():
    x, y = bouton_haut
    pyxel.rectb(x, y, Taille_bouton, Taille_bouton, Color.GRAY)
    pyxel.tri(x + 6, y + 3, x + 3, y + 8, x + 9, y + 8, Color.WHITE)

    x, y = bouton_bas
    pyxel.rectb(x, y, Taille_bouton, Taille_bouton, Color.GRAY)
    pyxel.tri(x + 3, y + 4, x + 9, y + 4, x + 6, y + 9, Color.WHITE)

    x, y = bouton_gauche
    pyxel.rectb(x, y, Taille_bouton, Taille_bouton, Color.GRAY)
    pyxel.tri(x + 3, y + 6, x + 8, y + 3, x + 8, y + 9, Color.WHITE)

    x, y = bouton_droite
    pyxel.rectb(x, y, Taille_bouton, Taille_bouton, Color.GRAY)
    pyxel.tri(x + 9, y + 6, x + 4, y + 3, x + 4, y + 9, Color.WHITE)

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
    
    ##\--------Logique de detection et d'affichage du contenu de la carte (pour les murs, boites et cible)---------/
    for i in range(len(carte_test)):
        for j in range(len(carte_test[i])):
            case_x = j * TILE_SIZE
            case_y = i * TILE_SIZE + HUD_HEIGHT

            if carte_test[i][j] == "#":
                pyxel.rect(case_x, case_y, TILE_SIZE, TILE_SIZE, Color.NAVY)
            elif carte_test[i][j] == " ":
                pyxel.rect(case_x, case_y, TILE_SIZE, TILE_SIZE, Color.DARK_BLUE)
            elif carte_test[i][j] == ".":
                pyxel.rect(case_x, case_y, TILE_SIZE, TILE_SIZE, Color.DARK_BLUE)
                centre_x = case_x + TILE_SIZE // 2
                centre_y = case_y + TILE_SIZE // 2
                pyxel.circ(centre_x, centre_y, 3, Color.WHITE)


    for bx, by in boxLists:                             ## parcourt toutes les coordonnes de la liste de boite
        if not carte_test[by][bx] == ".":               ## si la boite n'est pas sur une cible on colorie la case en marron, sinon en vert
            pyxel.rect(bx * TILE_SIZE, by * TILE_SIZE + HUD_HEIGHT, TILE_SIZE, TILE_SIZE, Color.BROWN)
        else:
            pyxel.rect(bx * TILE_SIZE, by * TILE_SIZE + HUD_HEIGHT, TILE_SIZE, TILE_SIZE, Color.GREEN)

    
    ## dessine le carre du joueur, centre au milieu de sa case actuelle
    player_size = 10
    marge = (TILE_SIZE - player_size) // 2
    pyxel.rect(player_x * TILE_SIZE + marge, player_y * TILE_SIZE + marge + HUD_HEIGHT, player_size, player_size, Color.YELLOW)

    dessiner_hud()                                                    ## dessine le HUD en dernier, par-dessus tout
    dessiner_boutons()                                                ## dessine les fleches dans la zone du bas

if levels:
    charge_levels()

pyxel.run(update, draw)
