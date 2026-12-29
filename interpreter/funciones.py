from abc import ABC, abstractmethod

from errors.errores import ErrorDeEjecucion
from interpreter.constantes import CONSTANTES
from interpreter.ejecucion import es_numero
from interpreter.percepciones import distancia
from world.criatura import Criatura


class FuncionBase(ABC):
    nombre = None
    num_argumentos = 0

    @abstractmethod
    def evaluar(self, criatura, mundo, valores, linea):
        pass


class FuncionDeCasilla(FuncionBase):
    # Lo común a see y name: reciben (x, y).
    num_argumentos = 2

    def leer_posicion(self, valores, linea):
        x, y = valores
        if not (es_numero(x) and es_numero(y)):
            raise ErrorDeEjecucion(f"'{self.nombre}' esperaba dos números", linea)
        return x, y


class See(FuncionDeCasilla):
    nombre = "see"

    def evaluar(self, criatura, mundo, valores, linea):
        x, y = self.leer_posicion(valores, linea)
        # La visión se comprueba antes que todo lo demás.
        if distancia(criatura, x, y) > criatura.programa.vision:
            return CONSTANTES["NONE"]
        casilla = mundo.casilla(x, y)
        if casilla is None:                  # el borde es como un muro
            return CONSTANTES["OBJECT"]
        ocupante = casilla.ocupante
        if ocupante is None:
            return CONSTANTES["GROUND"]
        if not isinstance(ocupante, Criatura):
            return CONSTANTES["OBJECT"]
        if ocupante.programa.faccion == criatura.programa.faccion:
            return CONSTANTES["ALLY"]
        return CONSTANTES["ENEMY"]


class Name(FuncionDeCasilla):
    nombre = "name"

    def evaluar(self, criatura, mundo, valores, linea):
        x, y = self.leer_posicion(valores, linea)
        casilla = mundo.casilla(x, y)
        if casilla is None or distancia(criatura, x, y) > criatura.programa.vision:
            return ""
        if casilla.ocupante is not None:
            return casilla.ocupante.nombre
        return casilla.terreno.nombre


def todas_las_clases(clase):
    # Las hijas, nietas, etc. que sí tienen nombre.
    for hija in clase.__subclasses__():
        if hija.nombre is not None:
            yield hija
        yield from todas_las_clases(hija)


REGISTRO_FUNCIONES = {c.nombre: c() for c in todas_las_clases(FuncionBase)}
