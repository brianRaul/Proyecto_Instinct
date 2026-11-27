#Compilar = lexer + parser + analizador semántico.
from interpreter.analizador import analizar
from interpreter.parser import parsear_programa
from interpreter.lexer import tokenizar

def compilar(codigo):                                   
    return analizar(parsear_programa( tokenizar(codigo)) ) # forma: lexer + parser  # significado: catálogo 


def compilar_archivo(ruta):
    with open(ruta, encoding="utf-8") as f:  
        return compilar(f.read())

