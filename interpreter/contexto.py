from errors.errores import ErrorDeEjecucion
from interpreter.acciones import REGISTRO
from interpreter.constantes import CONSTANTES
from interpreter.funciones import REGISTRO_FUNCIONES
from interpreter.percepciones import PERCEPCIONES


class Contexto:
    # El puente entre los nodos del programa y UNA criatura en el mundo.
    def __init__(self, criatura, mundo):
        self.criatura = criatura
        self.mundo = mundo

    # ---------- Lo que piden los nodos ----------

    def leer(self, nombre, linea):
        # Variable: constante, percepción o variable propia.
        if nombre in CONSTANTES:
            return CONSTANTES[nombre]
        if nombre in PERCEPCIONES:
            # Se calcula al leerla, con el estado actual del mundo.
            return PERCEPCIONES[nombre](self.criatura, self.mundo)
        if nombre in self.criatura.variables:
            return self.criatura.variables[nombre]
        raise ErrorDeEjecucion(f"La variable '{nombre}' no tiene valor", linea)

    def asignar(self, nombre, valor):
        # Asignacion: la variable se guarda en la criatura, no aquí.
        self.criatura.variables[nombre] = valor

    def saltar(self, etiqueta, linea):
        # Goto e IfGoto: cambiar la instrucción que toca.
        self.criatura.pc = self.criatura.programa.etiquetas[etiqueta]

    def realizar(self, nombre, valores, linea):
        # Accion: devuelve True si gastó el turno.
        accion = REGISTRO[nombre]
        return accion.ejecutar(self.criatura, self.mundo, valores, linea)

    def llamar(self, nombre, valores, linea):
        # Llamada: see y name.
        funcion = REGISTRO_FUNCIONES[nombre]
        return funcion.evaluar(self.criatura, self.mundo, valores, linea)

    # ---------- Ejecutar ----------

    def paso(self):
        # Ejecuta UNA instrucción. Devuelve True si el turno terminó.
        instrucciones = self.criatura.programa.instrucciones
        termina = False

        if self.criatura.pc < len(instrucciones):
            instruccion = instrucciones[self.criatura.pc]
            # Se avanza ANTES de ejecutar: así un goto puede cambiar pc.
            self.criatura.pc += 1
            termina = instruccion.ejecutar(self)

        # Al llegar al final: el próximo turno empieza en start (sección 2.7).
        if self.criatura.pc >= len(instrucciones):
            self.criatura.pc = self.criatura.programa.etiquetas["start"]
            termina = True

        return termina
