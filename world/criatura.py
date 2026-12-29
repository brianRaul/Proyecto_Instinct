from world.elementos import Elemento


class Criatura(Elemento):
    # Una criatura viva en el mundo. El Programa (compartido) dice QUÉ hace;
    # la Criatura guarda su estado propio: dónde está, cuánta vida tiene, en qué línea va.
    se_pisa = False                      # no se puede entrar en una casilla ocupada por una criatura

    def __init__(self, programa, x, y, vida=None):
        if vida is None:
            vida = programa.vida
        super().__init__(programa.nombre, vida)   # nombre = especie, reserva = vida
        self.programa = programa
        self.x = x
        self.y = y
        self.edad = 0
        self.variables = {}
        self.pc = programa.etiquetas["start"]
        self.espera = 0
        self.objetivos = {}      # a quién está mirando (para los empates)

    # 'vida' y 'reserva' son el mismo dato con dos nombres
    @property
    def vida(self):
        return self.reserva

    @vida.setter
    def vida(self, valor):
        self.reserva = valor

    def esta_viva(self):
        return self.reserva > 0 and self.edad < self.programa.esperanza_vida

    def debe_desaparecer(self):
        return not self.esta_viva()