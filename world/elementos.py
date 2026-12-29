from abc import ABC, abstractmethod


class TipoTerreno:
    # Lo que dice un archivo .te: igual para todos los terrenos de ese tipo.
    def __init__(self, nombre, caracter, reserva_max, regen):
        self.nombre = nombre
        self.caracter = caracter
        self.reserva_max = reserva_max
        self.regen = regen


class TipoObjeto:
    # Lo que dice un archivo .ob.
    def __init__(self, nombre, caracter, reserva_max):
        self.nombre = nombre
        self.caracter = caracter
        self.reserva_max = reserva_max


class Elemento(ABC):
    # Todo lo que ocupa una casilla: terreno, objeto o criatura.
    se_pisa = False

    def __init__(self, nombre, reserva):
        self.nombre = nombre
        self.reserva = reserva

    def recibir_dano(self, cantidad):
        self.reserva -= cantidad

    @abstractmethod
    def debe_desaparecer(self):
        pass


class Terreno(Elemento):
    se_pisa = True

    def __init__(self, tipo):
        super().__init__(tipo.nombre, tipo.reserva_max)
        self.tipo = tipo

    def recibir_dano(self, cantidad):
        nueva = self.reserva - cantidad
        # se mantiene entre 0 y el máximo de este terreno
        self.reserva = max(0, min(nueva, self.tipo.reserva_max))

    def regenerar(self):
        self.reserva = min(self.reserva + self.tipo.regen, self.tipo.reserva_max)

    def debe_desaparecer(self):
        return False  # el terreno siempre sigue


class Objeto(Elemento):
    def __init__(self, tipo):
        super().__init__(tipo.nombre, tipo.reserva_max)
        self.tipo = tipo

    def recibir_dano(self, cantidad):
            # nunca pasa de su máximo
            self.reserva = min(self.reserva - cantidad, self.tipo.reserva_max)

    def debe_desaparecer(self):
        return self.reserva <= 0
