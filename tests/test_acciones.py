# Pruebas de las acciones. Se ejecutan con: python -m tests.test_acciones
from world.cargador import Cargador
from world.mundo import Mundo
from interpreter.compilador import compilar_archivo
from interpreter.acciones import REGISTRO
from errors.errores import ErrorDeEjecucion

catalogo = Cargador().cargar("data")
hobbit = compilar_archivo("data/creatures/hobbit.ins")


def preparar():
    # Un mundo nuevo con una criatura en (0, 1).
    mundo = Mundo(catalogo.mapas["Plain with rocks"], catalogo)
    return mundo, mundo.colocar(hobbit, 0, 1)


def hacer(nombre, criatura, mundo, *valores):
    return REGISTRO[nombre].ejecutar(criatura, mundo, list(valores), 1)


def falla(nombre, criatura, mundo, *valores):
    try:
        hacer(nombre, criatura, mundo, *valores)
    except ErrorDeEjecucion:
        return True
    return False


assert sorted(REGISTRO) == ["attack", "consume", "move", "reproduce",
                            "roar", "say", "wait"]

# wait
mundo, a = preparar()
assert hacer("wait", a, mundo, 3) and a.espera == 2
hacer("wait", a, mundo, -5)
assert a.espera == 0

# move: hay una roca en (3, 1), así que se detiene en (2, 1)
hacer("move", a, mundo, 1, 0, 10)
assert (a.x, a.y) == (2, 1)

# attack: a un objeto, al terreno propio y a otra criatura
hacer("attack", a, mundo, 1, 0, 30)
assert mundo.casilla(3, 1).ocupante.reserva == 70
hacer("attack", a, mundo, 0, 0, 10)
assert mundo.casilla(2, 1).terreno.reserva == 90
assert a.vida == 60
b = mundo.colocar(hobbit, 1, 1)
hacer("attack", a, mundo, -1, 0, 100)
assert b not in mundo.criaturas and mundo.casilla(1, 1).ocupante is None

# consume: gana vida; fuera del mapa no hace nada
mundo, a = preparar()
hacer("consume", a, mundo, 0, 0, 10, 5)
assert a.vida == 65
hacer("consume", a, mundo, -1, 0, 10, 5)
assert a.vida == 65

# reproduce
hacer("reproduce", a, mundo, 1, 0, 20)
cria = mundo.casilla(1, 1).ocupante
assert a.vida == 45 and cria.vida == 20 and cria.edad == 0
hacer("reproduce", a, mundo, 1, 0, 20)      # casilla ocupada
hacer("reproduce", a, mundo, 0, 1, 45)      # no tiene MÁS de 45
assert a.vida == 45 and len(mundo.criaturas) == 2

# roar: se oye en el tick siguiente
hacer("roar", a, mundo, 7)
assert mundo.rugidos_anteriores == []
mundo.terminar_tick()
assert mundo.rugidos_anteriores[0][3] == "7"

# say: no consume turno
assert hacer("say", a, mundo, "hola") is False
assert mundo.registro == ["Hobbit: hola"]

# errores de ejecución
assert falla("move", a, mundo, 2, 0, 1)
assert falla("attack", a, mundo, "a", 0, 1)

print("Todas las pruebas de acciones pasaron")
