from world.criatura import Criatura
from world.elementos import Objeto
# nombre:función(criatura, mundo)
PERCEPCIONES = {}      


def percepcion(nombre):
    #anota la función en el diccionario.
    def anotar(funcion):
        PERCEPCIONES[nombre] = funcion
        return funcion
    return anotar


def distancia(c, x, y):
    # El mayor de los dos desplazamientos
    return max(abs(x - c.x), abs(y - c.y))


def signo(n):
    return (n > 0) - (n < 0)      # 1, 0 o -1


#Sobre sí misma
percepcion("health")(lambda c, m: c.vida)
percepcion("age")(lambda c, m: c.edad)
percepcion("lifespan")(lambda c, m: c.programa.esperanza_vida)
percepcion("vision")(lambda c, m: c.programa.vision)
percepcion("species")(lambda c, m: c.programa.nombre)
percepcion("faction")(lambda c, m: c.programa.faccion)
percepcion("x")(lambda c, m: c.x)
percepcion("y")(lambda c, m: c.y)
percepcion("terrain_here")(lambda c, m: m.casilla(c.x, c.y).terreno.nombre)
percepcion("reserve_here")(lambda c, m: m.casilla(c.x, c.y).terreno.reserva)


# Sobre el mundo, sin contarse a sí misma 
def otras(c, m):
    return [o for o in m.criaturas if o is not c]


def es_aliada(c, o):
    return o.programa.faccion == c.programa.faccion


percepcion("width")(lambda c, m: m.ancho)
percepcion("height")(lambda c, m: m.alto)
percepcion("tick")(lambda c, m: m.tick)
percepcion("total_creatures")(lambda c, m: len(otras(c, m)))
percepcion("total_allies")(lambda c, m: sum(es_aliada(c, o) for o in otras(c, m)))
percepcion("total_enemies")(lambda c, m: sum(not es_aliada(c, o) for o in otras(c, m)))
# Se calcula cada vez que se lee: por eso da un número nuevo.
percepcion("random")(lambda c, m: m.azar.randint(0, 99))


#Sobre lo cercano 
def cercanas(c, m, aliadas):
    # Lista de (elemento, x, y) de aliadas o enemigas visibles.
    return [(o, o.x, o.y) for o in otras(c, m)
            if es_aliada(c, o) == aliadas
            and distancia(c, o.x, o.y) <= c.programa.vision]


def objetos_cercanos(c, m):
    v = c.programa.vision
    lista = []
    # Solo se mira el cuadrado visible, sin salir del mapa.
    for y in range(max(0, c.y - v), min(m.alto, c.y + v + 1)):
        for x in range(max(0, c.x - v), min(m.ancho, c.x + v + 1)):
            ocupante = m.casilla(x, y).ocupante
            if isinstance(ocupante, Objeto):
                lista.append((ocupante, x, y))
    return lista


BUSQUEDAS = {
    "enemy": lambda c, m: cercanas(c, m, False),
    "ally": lambda c, m: cercanas(c, m, True),
    "object": objetos_cercanos,
}


def objetivo(c, m, tipo):
    # El más cercano, o None. En un empate se mantiene el anterior.
    candidatos = BUSQUEDAS[tipo](c, m)
    if not candidatos:
        c.objetivos.pop(tipo, None)
        return None
    minima = min(distancia(c, x, y) for _, x, y in candidatos)
    empatados = [t for t in candidatos if distancia(c, t[1], t[2]) == minima]
    for t in empatados:
        if t[0] is c.objetivos.get(tipo):
            return t
    c.objetivos[tipo] = empatados[0][0]
    return empatados[0]


def registrar_cercanas(tipo):
    def dist(c, m):
        t = objetivo(c, m, tipo)
        return -1 if t is None else distancia(c, t[1], t[2])

    def dx(c, m):
        t = objetivo(c, m, tipo)
        return 0 if t is None else signo(t[1] - c.x)

    def dy(c, m):
        t = objetivo(c, m, tipo)
        return 0 if t is None else signo(t[2] - c.y)

    percepcion(tipo + "_dist")(dist)
    percepcion(tipo + "_dx")(dx)
    percepcion(tipo + "_dy")(dy)


for tipo in BUSQUEDAS:
    registrar_cercanas(tipo)

percepcion("allies_near")(lambda c, m: len(cercanas(c, m, True)))
percepcion("enemies_near")(lambda c, m: len(cercanas(c, m, False)))
percepcion("objects_near")(lambda c, m: len(objetos_cercanos(c, m)))


#  Rugidos del tick anterior, no se oye a sí misma
def oidos(c, m):
    return [(quien, texto) for quien, x, y, texto in m.rugidos_anteriores
            if quien is not c and distancia(c, x, y) <= c.programa.vision]


percepcion("roars_near")(lambda c, m: len({quien for quien, _ in oidos(c, m)}))
percepcion("last_roar")(lambda c, m: oidos(c, m)[-1][1] if oidos(c, m) else "")
