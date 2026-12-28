# Pruebas de la clase Mundo. Se ejecutan con: python -m tests.test_mundo
from world.cargador import Cargador
from world.mundo import Mundo
from interpreter.compilador import compilar_archivo

catalogo = Cargador().cargar("data")
mundo = Mundo(catalogo.mapas["Plain with rocks"], catalogo)
hobbit = compilar_archivo("data/creatures/hobbit.ins")

# Colocar: sí sobre hierba; no sobre roca, fuera del mapa ni sobre otra criatura
criatura = mundo.colocar(hobbit, 0, 0)
assert criatura is not None
assert mundo.colocar(hobbit, 3, 1) is None
assert mundo.colocar(hobbit, -1, 0) is None
assert mundo.colocar(hobbit, 0, 0) is None

# Mover
assert mundo.mover(criatura, 1, 0)
assert mundo.casilla(0, 0).ocupante is None
assert mundo.casilla(1, 0).ocupante is criatura

# Final del tick: pierde vida, envejece y el terreno se regenera
mundo.casilla(5, 5).terreno.recibir_dano(50)
mundo.terminar_tick()
assert criatura.vida == 59
assert criatura.edad == 1
assert mundo.casilla(5, 5).terreno.reserva == 52

# Un objeto sin reserva desaparece
mundo.casilla(3, 1).ocupante.recibir_dano(100)
mundo.terminar_tick()
assert mundo.casilla(3, 1).ocupante is None

# Una criatura sin vida desaparece
criatura.vida = 1
mundo.terminar_tick()
assert mundo.criaturas == []
assert mundo.casilla(1, 0).ocupante is None

print("Todas las pruebas de Mundo pasaron")