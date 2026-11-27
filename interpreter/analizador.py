# Qué comprueba:
#  1. asignación a una percepción o a una constante
#  2. acción con nombre desconocido
#  3. función con nombre desconocido
#  4. acción o función con número de argumentos distinto del esperado

# qué NO comprueba, a propósito: "variable que se lee antes de asignarse".
# lo clasificamos como error de EJECUCIÓN, así que lo detectará el intérprete.

from interpreter.catalogo import ACCIONES, FUNCIONES, CONSTANTES, PERCEPCIONES
from errors.errores import ErrorDeCompilacion


class Analizador:
    def __init__(self, acciones=ACCIONES, funciones=FUNCIONES,
                 constantes=CONSTANTES, percepciones=PERCEPCIONES):
        self.acciones = acciones
        self.funciones = funciones
        self.solo_lectura = set(constantes) | set(percepciones)

    # punto de entrada 
    def analizar(self, programa):
        for instruccion in programa.instrucciones:
            self.visitar(instruccion)
        return programa

    #  despachador: llama a visitar_<NombreDeLaClase>
    def visitar(self, nodo):
        metodo = getattr(self, "visitar_" + type(nodo).__name__)
        metodo(nodo)

    # instrucciones 
    def visitar_Asignacion(self, nodo):
        if nodo.nombre in self.solo_lectura:
            raise ErrorDeCompilacion(
                f"No se puede asignar a '{nodo.nombre}': es una percepción o una constante",
                nodo.linea)
        self.visitar(nodo.expresion)

    def visitar_Goto(self, nodo):
        pass  # las etiquetas ya las validó el parser

    def visitar_IfGoto(self, nodo):
        self.visitar(nodo.condicion)

    def visitar_Accion(self, nodo):
        self.comprobar_llamada(nodo, self.acciones, "Acción")
        for argumento in nodo.argumentos:
            self.visitar(argumento)

    #  expresiones 
    def visitar_Llamada(self, nodo):
        self.comprobar_llamada(nodo, self.funciones, "Función")
        for argumento in nodo.argumentos:
            self.visitar(argumento)

    def visitar_Unaria(self, nodo):
        self.visitar(nodo.operando)

    def visitar_Binaria(self, nodo):
        self.visitar(nodo.izquierda)
        self.visitar(nodo.derecha)

    def visitar_Numero(self, nodo):
        pass

    def visitar_Cadena(self, nodo):
        pass

    def visitar_Variable(self, nodo):
        pass  # leer una variable nunca asignada es error de ejecución, no de compilación

    # utilidad compartida por acciones y funciones 
    def comprobar_llamada(self, nodo, catalogo, tipo):
        if nodo.nombre not in catalogo:
            raise ErrorDeCompilacion(f"{tipo} desconocida: '{nodo.nombre}'", nodo.linea)
        esperados = catalogo[nodo.nombre]
        recibidos = len(nodo.argumentos)
        if recibidos != esperados:
            raise ErrorDeCompilacion(
                f"{tipo} '{nodo.nombre}' espera {esperados} argumento(s) y recibió {recibidos}",
                nodo.linea)


def analizar(programa):
    return Analizador().analizar(programa)

