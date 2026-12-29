from errors.errores import ErrorDeEjecucion
from interpreter.contexto import Contexto

MAX_LINEAS = 100    


class Simulador:
    def __init__(self, mundo):
        self.mundo = mundo

    def avanzar_tick(self):
        # Copia de la lista: las crías nuevas no juegan en este tick.
        turnos = list(self.mundo.criaturas)
        # orden al azar
        self.mundo.azar.shuffle(turnos)      

        for criatura in turnos:
            # Puede haber muerto antes de que le tocara.
            if criatura in self.mundo.criaturas:
                self._jugar_turno(criatura)

        self.mundo.terminar_tick()

    def _jugar_turno(self, criatura):
        if criatura.espera > 0:              # está esperando (wait)
            criatura.espera -= 1
            return

        contexto = Contexto(criatura, self.mundo)
        try:
            for _ in range(MAX_LINEAS):
                if contexto.paso():          # True: el turno terminó
                    return
        except ErrorDeEjecucion as error:
            self._matar(criatura, str(error))
        except (ValueError, OverflowError, MemoryError, RecursionError):
            # por ejemplo, un número demasiado grande
            self._matar(criatura, "error interno al ejecutar (¿número demasiado grande?)")

    def _matar(self, criatura, motivo):
        self.mundo.anotar(f"{criatura.nombre} murió: {motivo}")
        self.mundo.quitar(criatura)
