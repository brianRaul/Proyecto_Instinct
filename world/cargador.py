from pathlib import Path

from world.elementos import TipoTerreno, TipoObjeto
from world.catalogo import Catalogo, Mapa
from errors.errores import ErrorDeCarga, ErrorDeCompilacion
from interpreter.compilador import compilar_archivo

# La base oficial: exactamente estos valores.
BASE_TERRENO = {
    "clase": "terreno",
    "nombre": "Grass",
    "char": ".",
    "resource_max": 100,
    "regen": 2,
}
BASE_OBJETO = {"clase": "objeto", "nombre": "Rock", "char": "#", "resource_max": 100}

NOMBRES_RESERVADOS = {"Grass", "Rock"}
CHARS_RESERVADOS = {".", "#"}

# Claves que acepta cada clase de archivo (la primera es la del nombre).
CLAVES_TERRENO = ("terrain", "char", "resource_max", "regen")
CLAVES_OBJETO = ("object", "char", "resource_max")
CLAVES_NUMERICAS = ("resource_max", "regen")


class Cargador:
    def __init__(self):
        self.mensajes = []  # el registro: errores, avisos y conflictos

    def _avisar(self, texto):
        self.mensajes.append(texto)

    # Punto de entrada

    def cargar(self, carpeta_base):
        carpeta = Path(carpeta_base)

        candidatos = self._leer_carpeta(carpeta / "terrains", "*.te", "terreno")
        candidatos += self._leer_carpeta(carpeta / "objects", "*.ob", "objeto")

        candidatos = self._filtrar_base(candidatos)
        candidatos = self._quitar_duplicados_identicos(candidatos)
        candidatos = self._quitar_conflictos(candidatos)
        candidatos = self._asegurar_base(candidatos)

        catalogo = self._armar_catalogo(candidatos)
        self._cargar_mapas(carpeta / "maps", catalogo)
        self._cargar_criaturas(carpeta / "creatures", catalogo)
        return catalogo

    #leer un archivo

    def _leer_lineas(self, ruta):
        try:
            with open(ruta, "r", encoding="utf-8-sig") as archivo:
                return archivo.readlines()
        except UnicodeDecodeError:
            raise ErrorDeCarga(ruta.name, "el archivo no está codificado en UTF-8")
        except OSError as error:
            raise ErrorDeCarga(
                ruta.name, f"no se pudo leer el archivo ({error.strerror})"
            )

    def _palabras_sin_comentario(self, linea):

        palabras = []
        for posicion, palabra in enumerate(linea.split()):
            es_valor_de_char = posicion == 1 and palabras[0] == "char"
            if palabra.startswith("#") and not es_valor_de_char:
                break
            palabras.append(palabra)
        return palabras

    def _leer_definicion(self, ruta, clase):
        # Lee un .te o un .ob y devuelve un diccionario con sus datos.
        if clase == "terreno":
            claves = CLAVES_TERRENO
        else:
            claves = CLAVES_OBJETO

        crudos = {}
        for numero, linea in enumerate(self._leer_lineas(ruta), start=1):
            partes = self._palabras_sin_comentario(linea)
            # línea vacía o solo comentario
            if len(partes) == 0:
                continue
            # compruebo que tenga exactamente tamano 2
            if len(partes) != 2:
                pista = ""
                if len(partes) > 2 and partes[0] == "char" and partes[1] == "#":
                    pista = " (si el valor de char es '#', el comentario necesita su propio '#')"
                raise ErrorDeCarga(
                    ruta.name,
                    f"se esperaba 'clave valor', se encontró: '{' '.join(partes)}'{pista}",
                    numero,
                )

            clave, valor = partes
            if clave not in claves:
                raise ErrorDeCarga(
                    ruta.name, f"la clave '{clave}' no está permitida", numero
                )
            if clave in crudos:
                raise ErrorDeCarga(
                    ruta.name, f"la clave '{clave}' está repetida", numero
                )

            if clave in CLAVES_NUMERICAS:
                try:
                    valor = int(valor)
                except ValueError:
                    raise ErrorDeCarga(
                        ruta.name,
                        f"'{valor}' no es un número válido para '{clave}'",
                        numero,
                    )
                if clave == "resource_max" and valor < 1:
                    raise ErrorDeCarga(
                        ruta.name, "resource_max debe ser al menos 1", numero
                    )
                if clave == "regen" and valor < 0:
                    raise ErrorDeCarga(ruta.name, "regen no puede ser negativo", numero)

            if clave == "char" and len(valor) != 1:
                raise ErrorDeCarga(
                    ruta.name, "el char debe tener exactamente un carácter", numero
                )

            crudos[clave] = valor

        for clave in claves:
            if clave not in crudos:
                raise ErrorDeCarga(ruta.name, f"falta la clave obligatoria '{clave}'")

        # Formato común para terrenos y objetos
        datos = {
            "clase": clase,
            "nombre": crudos[claves[0]],
            "char": crudos["char"],
            "resource_max": crudos["resource_max"],
        }
        if clase == "terreno":
            datos["regen"] = crudos["regen"]
        return datos

    def _leer_carpeta(self, carpeta, patron, clase):
        # Lee todos los archivos de una carpeta. Devuelve [(archivo, datos)].
        candidatos = []
        if not carpeta.is_dir():
            self._avisar(f"Aviso: no existe la carpeta '{carpeta.name}'")
            return candidatos

        for archivo in sorted(carpeta.glob(patron)):
            if not archivo.is_file():
                continue
            try:
                candidatos.append((archivo.name, self._leer_definicion(archivo, clase)))
            except ErrorDeCarga as error:
                self._avisar(f"Error: {error}")
        return candidatos

    #los filtros, en este orden

    def _filtrar_base(self, candidatos):
        # Quien use un nombre o un char de la base debe ser EXACTAMENTE la base.
        sobrevivientes = []
        for archivo, datos in candidatos:
            if datos["clase"] == "terreno":
                base = BASE_TERRENO
            else:
                base = BASE_OBJETO

            if datos != base:
                if datos["nombre"] in NOMBRES_RESERVADOS:
                    self._avisar(
                        f"Error: {archivo}: '{datos['nombre']}' es un nombre de la "
                        f"base y sus valores no coinciden con los oficiales"
                    )
                    continue
                if datos["char"] in CHARS_RESERVADOS:
                    self._avisar(
                        f"Error: {archivo}: el char '{datos['char']}' está "
                        f"reservado para la base"
                    )
                    continue
            sobrevivientes.append((archivo, datos))
        return sobrevivientes

    def _quitar_duplicados_identicos(self, candidatos):
        # Dos archivos que dicen exactamente lo mismo no son un conflicto.
        vistos = []
        sobrevivientes = []
        for archivo, datos in candidatos:
            if datos in vistos:
                self._avisar(
                    f"Aviso: {archivo} repite exactamente la definición de "
                    f"otro archivo; se ignora"
                )
                continue
            vistos.append(datos)
            sobrevivientes.append((archivo, datos))
        return sobrevivientes

    def _archivos_en_conflicto(self, candidatos, clave, que):
        # Archivos que comparten el mismo valor en 'clave' (nombre o char).
        grupos = {}
        for (
            archivo,
            datos,
        ) in candidatos:  # para saber que archivos comparten el mismo nombre o char
            valor = datos[clave]
            if valor not in grupos:
                grupos[valor] = []
            grupos[valor].append(archivo)

        rechazados = set()
        for valor, archivos in grupos.items():
            if len(archivos) > 1:
                self._avisar(
                    f"Conflicto: {que} '{valor}' lo declaran "
                    f"{', '.join(archivos)}; se rechazan todos"
                )
                rechazados.update(archivos)
        return rechazados

    def _quitar_conflictos(self, candidatos):
        # Mismo nombre o mismo char: se rechazan TODOS los implicados.
        rechazados = self._archivos_en_conflicto(candidatos, "nombre", "el nombre")
        rechazados.update(self._archivos_en_conflicto(candidatos, "char", "el char"))

        sobrevivientes = []
        for archivo, datos in candidatos:
            if archivo not in rechazados:
                sobrevivientes.append((archivo, datos))
        return sobrevivientes

    def _existe(self, candidatos, nombre):
        for archivo, datos in candidatos:
            if datos["nombre"] == nombre:
                return True
        return False

    def _asegurar_base(self, candidatos):
        # Si falta Grass o Rock, se usa la versión incorporada.
        resultado = list(candidatos)
        if not self._existe(resultado, "Grass"):
            self._avisar(
                "Aviso: no hay un terreno Grass válido; se usa la versión incorporada"
            )
            resultado.append(("(incorporado)", dict(BASE_TERRENO)))
        if not self._existe(resultado, "Rock"):
            self._avisar(
                "Aviso: no hay un objeto Rock válido; se usa la versión incorporada"
            )
            resultado.append(("(incorporado)", dict(BASE_OBJETO)))
        return resultado

    # armar el catálogo

    def _armar_catalogo(self, candidatos):
        # La base va primero: así Grass es el "primer terreno declarado".
        bases = []
        otros = []
        for archivo, datos in candidatos:
            if datos == BASE_TERRENO or datos == BASE_OBJETO:
                bases.append((archivo, datos))
            else:
                otros.append((archivo, datos))

        catalogo = Catalogo()
        for archivo, datos in bases + otros:
            if datos["clase"] == "terreno":
                catalogo.agregar_terreno(
                    TipoTerreno(
                        datos["nombre"],
                        datos["char"],
                        datos["resource_max"],
                        datos["regen"],
                    )
                )
            else:
                catalogo.agregar_objeto(
                    TipoObjeto(datos["nombre"], datos["char"], datos["resource_max"])
                )
        return catalogo

    # los mapas

    def _leer_mapa(self, ruta, catalogo):
        lineas = []  # pares (nº de línea real, texto)
        for numero, linea in enumerate(self._leer_lineas(ruta), start=1):
            texto = linea.strip()
            if texto != "":
                lineas.append((numero, texto))

        if len(lineas) == 0:
            raise ErrorDeCarga(ruta.name, "el archivo está vacío")

        nombre = lineas[0][1]
        filas = lineas[1:]
        if len(filas) == 0:
            raise ErrorDeCarga(ruta.name, "el mapa no tiene ninguna fila de casillas")

        ancho = len(filas[0][1])
        contenido = []
        for numero, fila in filas:
            if len(fila) != ancho:
                raise ErrorDeCarga(
                    ruta.name,
                    f"todas las filas deben medir lo mismo "
                    f"(la primera mide {ancho} y esta {len(fila)})",
                    numero,
                )
            for columna, caracter in enumerate(fila, start=1):
                if not catalogo.conoce_caracter(caracter):
                    raise ErrorDeCarga(
                        ruta.name,
                        f"el char '{caracter}' (columna {columna}) "
                        f"no es de ningún terreno ni objeto",
                        numero,
                    )
            contenido.append(fila)
        return Mapa(nombre, contenido)

    def _cargar_mapas(self, carpeta, catalogo):
        if not carpeta.is_dir():
            self._avisar(f"Aviso: no existe la carpeta '{carpeta.name}'")
            return

        for archivo in sorted(carpeta.glob("*.map")):
            if not archivo.is_file():
                continue
            try:
                mapa = self._leer_mapa(archivo, catalogo)
                if mapa.nombre in catalogo.mapas:
                    raise ErrorDeCarga(
                        archivo.name, f"ya existe un mapa con el nombre '{mapa.nombre}'"
                    )
                catalogo.agregar_mapa(mapa)
            except ErrorDeCarga as error:
                self._avisar(f"Error: {error}")

    # cargar criaturas
    def _cargar_criaturas(self, carpeta, catalogo):
        if not carpeta.is_dir():
            self._avisar(f"Aviso: no existe la carpeta '{carpeta.name}'")
            return

        for archivo in sorted(carpeta.glob("*.ins")):
            try:
                programa = compilar_archivo(archivo)
            except ErrorDeCompilacion as error:
                self._avisar(f"Error: {archivo.name}: {error}")
                continue  # sigue con la siguiente criatura

            if programa.nombre in catalogo.especies:
                self._avisar(
                    f"Error: {archivo.name}: ya existe la especie '{programa.nombre}'"
                )
                continue
            catalogo.especies[programa.nombre] = programa
