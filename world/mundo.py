import random

from world.casilla import Casilla
from world.elementos import Terreno, Objeto
from world.criatura import Criatura


class Mundo:
    # La cuadrícula donde ocurre la simulación.
    def __init__(self, mapa, catalogo, semilla=None):
        self.azar = random.Random(semilla)
        self.tick = 0
        self.ancho = mapa.ancho
        self.alto = mapa.alto
        # las criaturas que están vivas en el mapa
        self.criaturas = []
        self.rugidos = []              # los de este tick
        self.rugidos_anteriores = []   # los que se pueden oír ahora
        self.registro = []             # mensajes para mostrar

        # Lista de filas, y cada fila es una lista de casillas.
        self.casillas = []
        for fila in mapa.filas:
            nueva_fila = []
            for caracter in fila:
                nueva_fila.append(self._crear_casilla(caracter, catalogo))
            self.casillas.append(nueva_fila)

    def _crear_casilla(self, caracter, catalogo):
        tipo_terreno = catalogo.terreno_de(caracter)

        if tipo_terreno is not None:
            return Casilla(Terreno(tipo_terreno))

        # No es un terreno, entonces es un objeto
        # va encima del primer terreno declarado
        casilla = Casilla(Terreno(catalogo.terreno_por_defecto()))
        casilla.ocupante = Objeto(catalogo.objeto_de(caracter))
        return casilla

    def dentro(self, x, y):
        # La posición x,y está dentro del mapa?
        return 0 <= x < self.ancho and 0 <= y < self.alto

    def casilla(self, x, y):
        # Devuelve la casilla, o None si está fuera del mapa.
        if not self.dentro(x, y):
            return None
        return self.casillas[y][x]      

    #Criaturas 

    def colocar(self, programa, x, y, vida=None):
        # Crea una criatura en x,y. Devuelve None si no se puede.
        casilla = self.casilla(x, y)
        if casilla is None or not casilla.es_pisable:
            return None

        criatura = Criatura(programa, x, y, vida)
        casilla.ocupante = criatura
        self.criaturas.append(criatura)
        return criatura

    def quitar(self, criatura):
        # La saca de su casilla y también de la lista.
        self.casilla(criatura.x, criatura.y).ocupante = None
        self.criaturas.remove(criatura)

    def mover(self, criatura, x, y):
        # Lleva la criatura a x,y. Devuelve True si pudo.
        destino = self.casilla(x, y)
        if destino is None or not destino.es_pisable:
            return False

        self.casilla(criatura.x, criatura.y).ocupante = None
        destino.ocupante = criatura
        criatura.x = x
        criatura.y = y
        return True

    #Efectos de las acciones 

    def golpear(self, atacante, x, y, damage):
        # Golpea la casilla (x, y). Devuelve False si está fuera del mapa.
        casilla = self.casilla(x, y)
        if casilla is None:
            return False

        objetivo = casilla.ocupante
        # Sin ocupante, o si es su propia casilla (0, 0): se golpea el terreno.
        if objetivo is None or objetivo is atacante:
            casilla.terreno.recibir_dano(damage)
        else:
            objetivo.recibir_dano(damage)
            # Una criatura sin vida desaparece al momento (sección 3.4).
            # Un objeto agotado se quita al final del tick.
            if objetivo in self.criaturas and objetivo.vida <= 0:
                self.quitar(objetivo)
        return True

    def rugir(self, criatura, texto):
        self.rugidos.append((criatura, criatura.x, criatura.y, texto))

    def anotar(self, mensaje):
        self.registro.append(mensaje)

    #Final de cada tick 

    def terminar_tick(self):
        #Todas pierden 1 de vida y envejecen 1.
        for criatura in self.criaturas:
            criatura.vida -= 1
            criatura.edad += 1

        # Se quitan las muertas. Se recorre una copia de la lista
        # porque vamos borrando elementos de la original.
        for criatura in list(self.criaturas):
            if criatura.debe_desaparecer():
                self.quitar(criatura)

        #Regenerar terrenos y quitar objetos agotados.
        for fila in self.casillas:
            for casilla in fila:
                casilla.terreno.regenerar()
                # Aquí solo pueden quedar criaturas vivas u objetos.
                if casilla.ocupante is not None and casilla.ocupante.debe_desaparecer():
                    casilla.ocupante = None

        # Lo rugido en este tick se podrá oír en el siguiente.
        self.rugidos_anteriores = self.rugidos
        self.rugidos = []

        self.tick += 1
