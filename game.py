import pyxel

pyxel.init(156,156,title='Sokoban',fps=60)

def deplacement(x, y):
##attribution des touches zqsd et fleche directionnel pour le deplacement + nombre de pixel parcouru
    if pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.KEY_D):
        if x < 150 :
            x = x + 1  # 1 pixel vers la droite
    if pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.KEY_Q):
        if x > 0:
            x = x - 1  # 1 pixel vers la gauche
    if pyxel.btn(pyxel.KEY_DOWN) or pyxel.btn(pyxel.KEY_S):
        if y < 148 :
            y = y + 1  # 1 pixel vers le bas
    if pyxel.btn(pyxel.KEY_UP) or pyxel.btn(pyxel.KEY_Z):
        if y > 0 :
            y = y - 1  # 1 pixel vers le haut
    return x, y



def update():
    if pyxel.btnp(pyxel.KEY_ESCAPE):
        pyxel.quit()
    global deplacement_x,deplacement_y,fond_liste,tirs_liste,ennemi_liste,vies,score_,debut,difficulty
        
    deplacement_x, deplacement_y = deplacement(deplacement_x, deplacement_y)

def draw():
    pyxel.cls(0)
    pyxel.rect(deplacement_x, deplacement_y, 6, 8, 5)

deplacement_x=60
deplacement_y=60
pyxel.run(update, draw)
