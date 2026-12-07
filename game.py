import pyxel

pyxel.init(156,156,title='Sokoban',fps=60)

def update():
    if pyxel.btnp(pyxel.KEY_ESCAPE):
        pyxel.quit()

def draw():
    pyxel.cls(0)

pyxel.run(update, draw)
