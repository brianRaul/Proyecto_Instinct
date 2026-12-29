from interpreter.acciones import REGISTRO
from interpreter.constantes import CONSTANTES
from interpreter.funciones import REGISTRO_FUNCIONES
from interpreter.percepciones import PERCEPCIONES

# nombre , número de argumentos se arma solo desde acciones.py
ACCIONES = {nombre: accion.num_argumentos for nombre, accion in REGISTRO.items()}

# Funciones: nombre -> número de argumentos (se arma desde funciones.py)
FUNCIONES = {nombre: f.num_argumentos for nombre, f in REGISTRO_FUNCIONES.items()}

# CONSTANTES viene de constantes.py y PERCEPCIONES de percepciones.py

