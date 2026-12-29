class Mapa:
    # Un mapa ya validado: su nombre y sus filas de caracteres.
    def __init__(self, nombre, filas):
        self.nombre = nombre
        self.filas = filas
        self.alto = len(filas)
        self.ancho = len(filas[0])


class Catalogo:
    # Todo lo que se cargó bien. Lo llena el Cargador y lo lee el resto.
    def __init__(self):
        self.terrenos = {}            # nombre -> TipoTerreno (en orden de carga)
        self.objetos = {}             # nombre -> TipoObjeto
        self.mapas = {}               # nombre -> Mapa
        self._terreno_por_char = {}   # carácter -> TipoTerreno
        self._objeto_por_char = {}    # carácter -> TipoObjeto
        self.especies = {}            # nombre -> Programa

    def agregar_terreno(self, tipo):
        self.terrenos[tipo.nombre] = tipo
        self._terreno_por_char[tipo.caracter] = tipo

    def agregar_objeto(self, tipo):
        self.objetos[tipo.nombre] = tipo
        self._objeto_por_char[tipo.caracter] = tipo

    def agregar_mapa(self, mapa):
        self.mapas[mapa.nombre] = mapa

    def terreno_de(self, caracter):
        return self._terreno_por_char.get(caracter)

    def objeto_de(self, caracter):
        return self._objeto_por_char.get(caracter)

    def conoce_caracter(self, caracter):
        return caracter in self._terreno_por_char or caracter in self._objeto_por_char

    def terreno_por_defecto(self):
        # El primer terreno cargado: el que va debajo de los objetos.
        return list(self.terrenos.values())[0]
