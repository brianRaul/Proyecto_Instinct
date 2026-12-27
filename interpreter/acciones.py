from abc import ABC, abstractmethod

from errors.errores import ErrorDeEjecucion
from interpreter.ejecucion import es_numero


class AccionBase(ABC):
    # Molde común de todas las acciones
    nombre = None            
    num_argumentos = 0       
    consume_turno = True     # solo say lo cambia
    solo_numeros = True      # roar y say lo cambian

    def ejecutar(self, criatura, mundo, valores, linea):
        # Lo que todas hacen igual comprobar y luego aplicar.
        if self.solo_numeros:
            for valor in valores:
                if not es_numero(valor):
                    raise ErrorDeEjecucion(
                        f"'{self.nombre}' esperaba números y recibió un texto", linea)

        self.aplicar(criatura, mundo, valores, linea)
        return self.consume_turno

    def comprobar_direccion(self, dx, dy, linea):
        if dx not in (-1, 0, 1) or dy not in (-1, 0, 1):
            raise ErrorDeEjecucion(f"Dirección inválida: ({dx}, {dy})", linea)

    @abstractmethod
    def aplicar(self, criatura, mundo, valores, linea):
        # El efecto propio de cada acción.
        pass


class Wait(AccionBase):
    # wait(n) la criatura no hace nada durante n turnos.
    nombre = "wait"
    num_argumentos = 1

    def aplicar(self, criatura, mundo, valores, linea):
        n = max(1, valores[0])        # menor que 1 cuenta como 1
        criatura.espera = n - 1       # este turno ya cuenta como uno


class Move(AccionBase):
    # move(dx, dy, speed) avanza casilla por casilla.
    nombre = "move"
    num_argumentos = 3

    def aplicar(self, criatura, mundo, valores, linea):
        dx, dy, speed = valores
        self.comprobar_direccion(dx, dy, linea)

        for _ in range(speed):
            # mover devuelve False si la casilla no existe o está ocupada
            if not mundo.mover(criatura, criatura.x + dx, criatura.y + dy):
                break


class Attack(AccionBase):
    # attack(dx, dy, damage) golpea la casilla de al lado.
    nombre = "attack"
    num_argumentos = 3

    def aplicar(self, criatura, mundo, valores, linea):
        dx, dy, damage = valores
        self.comprobar_direccion(dx, dy, linea)
        mundo.golpear(criatura, criatura.x + dx, criatura.y + dy, damage)


class Consume(AccionBase):
    # consume(dx, dy, damage, heal) golpea y además gana vida.
    nombre = "consume"
    num_argumentos = 4

    def aplicar(self, criatura, mundo, valores, linea):
        dx, dy, damage, heal = valores
        self.comprobar_direccion(dx, dy, linea)

        # Fuera del mapa no se golpea nada, así que tampoco se cura.
        if mundo.golpear(criatura, criatura.x + dx, criatura.y + dy, damage):
            criatura.vida += heal


class Reproduce(AccionBase):
    # reproduce(dx, dy, health) crea una cría en la casilla de al lado.
    nombre = "reproduce"
    num_argumentos = 3

    def aplicar(self, criatura, mundo, valores, linea):
        dx, dy, health = valores
        self.comprobar_direccion(dx, dy, linea)

        # La madre debe tener mas vida de la que entrega.
        # health menor que 1 no crea cría (decisión nuestra).
        if health < 1 or criatura.vida <= health:
            return

        # colocar devuelve None si la casilla no está libre o no existe
        cria = mundo.colocar(criatura.programa,
                             criatura.x + dx, criatura.y + dy, health)
        if cria is not None:
            criatura.vida -= health


class Roar(AccionBase):
    # roar(value) un rugido que se oye en el tick siguiente.
    nombre = "roar"
    num_argumentos = 1
    solo_numeros = False

    def aplicar(self, criatura, mundo, valores, linea):
        mundo.rugir(criatura, str(valores[0]))


class Say(AccionBase):
    # say(value) muestra un texto. No consume turno.
    nombre = "say"
    num_argumentos = 1
    solo_numeros = False
    consume_turno = False

    def aplicar(self, criatura, mundo, valores, linea):
        mundo.anotar(f"{criatura.nombre}: {valores[0]}")

REGISTRO = {clase.nombre: clase() for clase in AccionBase.__subclasses__()}
