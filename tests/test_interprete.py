# Pruebas del compilador. Se ejecutan con: python -m tests.test_interprete
from interpreter.compilador import compilar, compilar_archivo
from interpreter.lexer import tokenizar
from errors.errores import ErrorDeCompilacion, ErrorDeEjecucion

CABECERA = """creature A
faction B
health 10
vision 3
lifespan 20
start:
"""


def calcular(expresion):
    # Compila "n = expresion" y devuelve su resultado.
    programa = compilar(CABECERA + "n = " + expresion)
    # Sin variables no hace falta contexto, por eso se pasa None.
    return programa.instrucciones[0].expresion.evaluar(None)


def falla_al_compilar(codigo):
    try:
        compilar(codigo)
    except ErrorDeCompilacion:
        return True
    return False


def falla_al_ejecutar(expresion):
    try:
        calcular(expresion)
    except ErrorDeEjecucion:
        return True
    return False


# Lexer
tipos = [token.tipo for token in tokenizar("x = 1 # comentario")]
assert tipos == ["IDENTIFICADOR", "ASIGNACION", "NUMERO", "FIN"]

# Expresiones y precedencia (sección 2.5)
assert calcular("1 + 2 * 3") == 7
assert calcular("(1 + 2) * 3") == 9
assert calcular("7 / 2") == 3
assert calcular("7 % 2") == 1
assert calcular("-7") == -7
assert calcular("3 < 5") == 1
assert calcular("not 0") == 1
assert calcular('1 or "a" and 0') == 1
assert calcular('"a" == "a"') == 1

# Errores de ejecución (sección 2.8)
assert falla_al_ejecutar("1 / 0")
assert falla_al_ejecutar('1 + "a"')
assert falla_al_ejecutar('"a" < "b"')

# Errores de compilación (sección 2.8)
assert falla_al_compilar("creature A\nstart:\nwait(1)")        # faltan claves
assert falla_al_compilar(CABECERA + "goto nada")               # etiqueta que no existe
assert falla_al_compilar(CABECERA + "a:\na:")                  # etiqueta duplicada
assert falla_al_compilar(CABECERA + "health = 5")              # asignar a una percepción
assert falla_al_compilar(CABECERA + "volar(1)")                # acción desconocida
assert falla_al_compilar(CABECERA + "move(1, 0)")              # faltan argumentos
assert falla_al_compilar(CABECERA + "n = (1 + 2")              # paréntesis sin cerrar

# Las criaturas de ejemplo del enunciado
for archivo in ["uruk", "hobbit", "ent", "dwarf"]:
    compilar_archivo("data/creatures/" + archivo + ".ins")

print("Todas las pruebas del intérprete pasaron")