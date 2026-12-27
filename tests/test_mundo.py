# Pruebas del Cargador. Se ejecutan con: python -m tests.test_cargador
import tempfile
from pathlib import Path
from world.cargador import Cargador


def escribir(carpeta, nombre, texto):
    ruta = carpeta / nombre
    ruta.parent.mkdir(parents=True, exist_ok=True)   # crea la subcarpeta si falta
    ruta.write_text(texto, encoding="utf-8")


# Los datos del proyecto cargan sin errores
cargador = Cargador()
catalogo = cargador.cargar("data")
assert cargador.mensajes == []
assert "Grass" in catalogo.terrenos
assert "Rock" in catalogo.objetos

# Archivos malos, en una carpeta temporal que se borra sola al terminar
with tempfile.TemporaryDirectory() as temporal:
    base = Path(temporal)
    escribir(base, "terrains/malo.te", "terrain Agua\nchar ~\nresource_max hola\nregen 1\n")
    escribir(base, "maps/bueno.map", "Bueno\n..#\n")
    escribir(base, "maps/malo.map", "Malo\n..Z\n")

    cargador = Cargador()
    catalogo = cargador.cargar(base)

    assert "Agua" not in catalogo.terrenos          # se rechaza el terreno malo
    assert "Bueno" in catalogo.mapas                # lo demás sigue cargando
    assert "Malo" not in catalogo.mapas             # char desconocido
    assert "Grass" in catalogo.terrenos             # se usa la base incorporada
    assert "Rock" in catalogo.objetos

print("Todas las pruebas del cargador pasaron")