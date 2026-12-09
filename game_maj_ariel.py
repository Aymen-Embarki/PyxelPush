from enum import IntEnum
from copy import deepcopy
import pyxel

TILE_SIZE = 16
player_x = 1
player_y = 2
boxLists = [(2, 2)]
niveau_actuel = 1 #numéro du niveau affiché dans le HUD
player_step = 0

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

carte_test = [
    "#####",
    "#   #",
    "#   #",
    "# . #",
    "#####",
]

## Lecture des niveaux dans niveaux.txt 
## dans le fichier : # mur, espace sol, . cible, @ joueur, $ boite
## les niveaux sont separés par une ligne vide
fichier1 = open("level1.txt")
fichier2 = open("level2.txt")
fichier3 = open("level3.txt")

niveau1 = fichier1.read()       ## probleme potentiel : stock tout en une chaine de charactere je crois est donc indexation impossible, utilise des prints pour verifie 
niveau2 = fichier2.read()
niveau3 = fichier3.read()

fichier1.close()
fichier2.close()
fichier3.close()

##print(niveau1)
##print(niveau2)
##print(niveau3)

print(carte_test)
carte_test = deepcopy(niveau1)  ## COPIE LE NIVEAU 1 ( LE CONTENU DE LA LISTE ) DANS LA LISTE CARTE_TEST ( REMPLACE SON CONTENU)
print(carte_test)

width = len(carte_test[0]) * 16   ## fenetre s'adapte a la longueur des cases max (horizontal et vertical)
height = len(carte_test) * 16
pyxel.init(width, height, title = 'Sokoban', fps = 60)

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
    if pyxel.btnp(pyxel.KEY_ESCAPE):
        pyxel.quit()
    global player_x, player_y, player_step, boxLists

    dx, dy = deplacement()                                                  ## recupere le vecteur de direction souhaite
    if dx == 0 and dy == 0: return; 
    
    nx = player_x + dx                                                      ## ajoute ceci a la coordone x et y du joueur (en gros c'est la case ou le joueur veux ce deplace)
    ny = player_y + dy

    if carte_test[ny][nx] == "#":                                           ## si c'est un mur on fait rien
        return
    elif (nx, ny) in boxLists:                                              ## si on tombe sur une case boite, on calcule les cases derriere la boite
        bnx = nx + dx
        bny = ny + dy
        if carte_test[bny][bnx] != "#" and (bnx, bny) not in boxLists:      ## si la case derriere n'est ni un mur ni une autre boite
            print("boite peux et va etre deplace!")                         ## on avance la boite aux nouvelles coordonnees et on avance le joueur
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

    print(f"Le joueur a fait : {player_step} step.")

def dessiner_hud():
                                                                      ## bande noire en haut de l'ecran avec les infos du jeu
    pyxel.rect(0, 0, width, 10, Color.BLACK)                          ## le fond du HUD
    pyxel.text(2, 2, "Niveau " + str(niveau_actuel), Color.WHITE)     ## le texte
    pyxel.text(45, 2, "Steps: " + str(player_step), Color.WHITE)

def draw():
    pyxel.cls(0)

    ##\--------Logique de detection et d'affichage du contenu de la carte (pour les murs, boites et cible)---------/
    for i in range(len(carte_test)):
        for j in range(len(carte_test[i])):
            if carte_test[i][j] == '#':
                pyxel.rect(j * TILE_SIZE, i * TILE_SIZE, TILE_SIZE, TILE_SIZE, Color.NAVY)
            elif carte_test[i][j] == ' ':
                pyxel.rect(j * TILE_SIZE, i * TILE_SIZE, TILE_SIZE, TILE_SIZE, Color.DARK_BLUE)
            elif carte_test[i][j] == '.':
                pyxel.rect(j * TILE_SIZE, i * TILE_SIZE, TILE_SIZE, TILE_SIZE, Color.DARK_BLUE)
                target_size = 1
                target_marge = (TILE_SIZE - target_size) // 2

                ## dessine le cercle au centre du carre ou faut depose la boite
                pyxel.circ(j * TILE_SIZE + target_marge, i * TILE_SIZE + target_marge, 5, Color.WHITE)

    for bx, by in boxLists:                             ## parcourt toutes les coordonnes de la liste de boite
        if not carte_test[by][bx] == ".":               ## si la boite n'est pas sur une cible on colorie la case en marron, sinon en vert
            pyxel.rect(bx * TILE_SIZE, by * TILE_SIZE, TILE_SIZE, TILE_SIZE, Color.BROWN)
        else:
            pyxel.rect(bx * TILE_SIZE, by * TILE_SIZE, TILE_SIZE, TILE_SIZE, Color.GREEN)
            print("Niveau reussi!")


    player_size = 10
    marge = (TILE_SIZE - player_size) // 2

    ## dessine le carre du joueur, centre au milieu de sa case actuelle
    pyxel.rect(player_x * TILE_SIZE + marge, player_y * TILE_SIZE + marge, player_size, player_size, Color.YELLOW)
    dessiner_hud()                                                    ## dessine le HUD en dernier, par-dessus tout

pyxel.run(update, draw)


## Ajout Ariel à implémenter

## Lire les .txt
def read_levels(niveau1):
    with open(niveau1) as f:            ## with open permet de fermer le fichier tout seul. A supprimer : niveaux1/2/3 fichier 1/2/3 deepcopy
        blocs = f.read().splitlines()("\n\n")
    return [bloc.spltlines() for bloc in blocs if bloc.strip()]

levels = [read_levels("levels.txt")]    ## A changer le .txt avec tous les niveaux

## Charger les niveaux

def charge_levels():
    global carte_test, boxLists, player_x, player_y, player_step
    brut = levels[niveau_actuel - 1]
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

## Definir la réussite du niveau

def victoire():
    for bx, by in boxLists:
        if carte_test[by][bx] != ".":
            return False
    return True

## A ajouter : Mettre à jour Update