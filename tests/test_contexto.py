# Pruebas del Contexto. Se ejecutan con: python -m tests.test_contexto
from world.cargador import Cargador
from world.mundo import Mundo
from interpreter.compilador import compilar
from interpreter.contexto import Contexto
from errors.errores import ErrorDeEjecucion

CODIGO = """creature Prueba
faction B
health 10
vision 3
lifespan 20
start:
    n = 1 + 2
    say("hola")
    move(1, 0, n)
    goto start
"""

catalogo = Cargador().cargar("data")
mundo = Mundo(catalogo.mapas["Plain with rocks"], catalogo)
criatura = mundo.colocar(compilar(CODIGO), 0, 0)
ctx = Contexto(criatura, mundo)

assert ctx.paso() is False                 # asignar no gasta turno
assert criatura.variables == {"n": 3}
assert ctx.paso() is False                 # say tampoco
assert mundo.registro == ["Prueba: hola"]
assert ctx.paso() is True                  # move termina el turno
assert (criatura.x, criatura.y) == (3, 0)
assert ctx.paso() is False                 # goto vuelve a start
assert criatura.pc == 0

assert ctx.leer("ENEMY", 1) == 3
try:
    ctx.leer("nada", 1)
    assert False, "debía fallar"
except ErrorDeEjecucion:
    pass

# ---------- Percepciones, see y name ----------
mundo = Mundo(catalogo.mapas["Plain with rocks"], catalogo, semilla=1)
yo = mundo.colocar(compilar(CODIGO), 0, 1)
rival = mundo.colocar(compilar(CODIGO.replace("faction B", "faction C")), 2, 1)
ctx = Contexto(yo, mundo)

assert ctx.leer("health", 1) == 10
assert ctx.leer("enemy_dist", 1) == 2
assert ctx.leer("enemy_dx", 1) == 1 and ctx.leer("enemy_dy", 1) == 0
assert ctx.leer("ally_dist", 1) == -1
assert ctx.leer("total_creatures", 1) == 1
assert ctx.llamar("see", [0, 1], 1) == 2       # ella misma: ALLY
assert ctx.llamar("see", [2, 1], 1) == 3       # ENEMY
assert ctx.llamar("see", [3, 1], 1) == 1       # roca
assert ctx.llamar("see", [-1, 1], 1) == 1      # borde
assert ctx.llamar("see", [10, 1], 1) == -1     # fuera de la visión
assert ctx.llamar("name", [3, 1], 1) == "Rock"
assert ctx.llamar("name", [1, 1], 1) == "Grass"
assert ctx.llamar("name", [-1, 1], 1) == ""

mundo.rugir(rival, "grr")
assert ctx.leer("roars_near", 1) == 0
mundo.terminar_tick()
assert ctx.leer("roars_near", 1) == 1 and ctx.leer("last_roar", 1) == "grr"
assert ctx.leer("tick", 1) == 1

# ---------- Las cuatro criaturas del enunciado, 200 ticks ----------
especies = Cargador().cargar("data").especies
mundo = Mundo(catalogo.mapas["Plain with rocks"], catalogo, semilla=7)
for i, nombre in enumerate(sorted(especies)):
    mundo.colocar(especies[nombre], 2 + 3 * i, 4)

for _ in range(200):
    for c in list(mundo.criaturas):
        if c not in mundo.criaturas:     # murió antes de su turno
            continue
        if c.espera > 0:
            c.espera -= 1
            continue
        ctx = Contexto(c, mundo)
        for _ in range(100):             # máximo 100 líneas por turno
            if ctx.paso():
                break
    mundo.terminar_tick()

print("Todas las pruebas del contexto pasaron")
