# Compilar = lexer + parser + analizador semántico.
from interpreter.analizador import analizar
from interpreter.parser import parsear_programa
from interpreter.lexer import tokenizar
from errors.errores import ErrorDeCompilacion

def compilar(codigo):
    return analizar(
        parsear_programa(tokenizar(codigo))
    )  # forma: lexer + parser  # significado: catálogo


def compilar_archivo(ruta):
    try:
        with open(ruta, encoding="utf-8-sig") as f:
            codigo = f.read()
    except UnicodeDecodeError:
        # convertimos el error de Python en un error de nuestro lenguaje
        raise ErrorDeCompilacion("El archivo no está codificado en UTF-8")
    return compilar(codigo)