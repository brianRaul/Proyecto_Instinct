# Compilar = lexer + parser + analizador semántico.
from interpreter.analizador import analizar
from interpreter.parser import parsear_programa
from interpreter.lexer import tokenizar
from errors.errores import ErrorDeCompilacion


def compilar(codigo):
    try:
        return analizar(parsear_programa(tokenizar(codigo)))
    except RecursionError:
        # Python se quedó sin niveles al recorrer una expresión muy profunda
        raise ErrorDeCompilacion("Expresión demasiado larga o anidada")


def compilar_archivo(ruta):
    try:
        with open(ruta, encoding="utf-8-sig") as f:
            codigo = f.read()
    except OSError:
        # el archivo no existe o no se puede leer
        raise ErrorDeCompilacion("No se pudo leer el archivo")
    except UnicodeDecodeError:
        # convertimos el error de Python en un error de nuestro lenguaje
        raise ErrorDeCompilacion("El archivo no está codificado en UTF-8")
    return compilar(codigo)
