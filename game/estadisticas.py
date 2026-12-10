import time


class Estadisticas:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.asteroides_destruidos = 0
        self.asteroides_grandes = 0
        self.asteroides_medianos = 0
        self.asteroides_pequenos = 0
        self.disparos_realizados = 0
        self.disparos_acertados = 0
        self.vidas_perdidas = 0
        self.powerups_recolectados = 0
        self.jefes_derrotados = 0
        self.oleada_alcanzada = 1
        self.tiempo_inicio = time.time()
        self.tiempo_final = 0
    
    def registrar_disparo(self):
        self.disparos_realizados += 1
    
    def registrar_acierto(self, nivel_asteroide):
        self.disparos_acertados += 1
        self.asteroides_destruidos += 1
        if nivel_asteroide == 3:
            self.asteroides_grandes += 1
        elif nivel_asteroide == 2:
            self.asteroides_medianos += 1
        else:
            self.asteroides_pequenos += 1
    
    def registrar_vida_perdida(self):
        self.vidas_perdidas += 1
    
    def registrar_powerup(self):
        self.powerups_recolectados += 1
    
    def registrar_jefe(self):
        self.jefes_derrotados += 1
    
    def finalizar(self, oleada):
        self.oleada_alcanzada = oleada
        self.tiempo_final = time.time()
    
    @property
    def tiempo_jugado(self):
        if self.tiempo_final == 0:
            return time.time() - self.tiempo_inicio
        return self.tiempo_final - self.tiempo_inicio
    
    @property
    def precision(self):
        if self.disparos_realizados == 0:
            return 0.0
        return (self.disparos_acertados / self.disparos_realizados) * 100
    
    def formatear_tiempo(self, segundos):
        minutos = int(segundos // 60)
        segs = int(segundos % 60)
        return f"{minutos:02d}:{segs:02d}"
    
    def generar_texto(self):
        """Retorna lista de líneas para mostrar"""
        return [
            ("ESTADÍSTICAS DE LA PARTIDA", (255, 220, 100)),
            ("", (255, 255, 255)),
            (f"Tiempo jugado: {self.formatear_tiempo(self.tiempo_jugado)}", (200, 200, 200)),
            (f"Oleada alcanzada: {self.oleada_alcanzada}", (200, 200, 200)),
            ("", (255, 255, 255)),
            ("COMBATE", (100, 200, 255)),
            (f"Disparos realizados: {self.disparos_realizados}", (200, 200, 200)),
            (f"Disparos acertados: {self.disparos_acertados}", (200, 200, 200)),
            (f"Precisión: {self.precision:.1f}%", (255, 220, 100)),
            ("", (255, 255, 255)),
            ("ASTEROIDES DESTRUIDOS", (100, 255, 100)),
            (f"Total: {self.asteroides_destruidos}", (200, 200, 200)),
            (f"  • Grandes: {self.asteroides_grandes}", (200, 200, 200)),
            (f"  • Medianos: {self.asteroides_medianos}", (200, 200, 200)),
            (f"  • Pequeños: {self.asteroides_pequenos}", (200, 200, 200)),
            ("", (255, 255, 255)),
            ("LOGROS", (255, 100, 200)),
            (f"Vidas perdidas: {self.vidas_perdidas}", (200, 200, 200)),
            (f"Power-ups recolectados: {self.powerups_recolectados}", (200, 200, 200)),
            (f"Jefes derrotados: {self.jefes_derrotados}", (200, 200, 200)),
        ]