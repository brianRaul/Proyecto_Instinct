"""Catálogo del lenguaje Instinct: los nombres que el lenguaje ya trae.

Fuente: instinct.pdf, secciones 2.4 (acciones) y 2.6 (funciones, constantes, percepciones).
Es solo DATOS. Para extender el lenguaje se añade una línea aquí y su clase en el intérprete.
"""

# Acciones: nombre -> número de argumentos
ACCIONES = {
    "wait": 1,
    "move": 3,
    "attack": 3,
    "consume": 4,
    "reproduce": 3,
    "roar": 1,
    "say": 1,
}

# Funciones usables dentro de expresiones: nombre -> número de argumentos
FUNCIONES = {
    "see": 2,
    "name": 2,
}

# Constantes (valor fijo, solo lectura)
CONSTANTES = {
    "NONE": -1,
    "GROUND": 0,
    "OBJECT": 1,
    "ALLY": 2,
    "ENEMY": 3,
}

# Percepciones (las rellena el simulador cada turno, solo lectura)
PERCEPCIONES = frozenset({
    # sobre sí misma
    "health", "age", "lifespan", "vision", "species", "faction",
    "x", "y", "terrain_here", "reserve_here",
    # sobre el mundo
    "width", "height", "tick",
    "total_creatures", "total_allies", "total_enemies", "random",
    # sobre lo cercano
    "allies_near", "enemies_near", "objects_near",
    "enemy_dist", "enemy_dx", "enemy_dy",
    "ally_dist", "ally_dx", "ally_dy",
    "object_dist", "object_dx", "object_dy",
    "roars_near", "last_roar",
})

