class Casilla:
    # El ocupante es un Objeto, una Criatura o None si la casilla está vacía.
    def __init__(self, terreno):
        # El terreno permanece en la casilla durante toda la simulación.
        self.terreno = terreno

        # Al crear la casilla todavía no hay objeto ni criatura en ella.
        self.ocupante = None

    @property
    def es_pisable(self):
        """Indica si una criatura puede entrar en esta casilla."""
        return self.terreno.se_pisa and self.ocupante is None
