import math
import pygame
from engines.physics_engine import EstadoCuerpo, calcular_segmento, paso_euler_implicito


class Enemigo(pygame.sprite.Sprite):
    def __init__(
        self,
        x_inicial: float,
        y_inicial: float,
        sprite: pygame.Surface,
        ancho_mundo: int,
        alto_mundo: int,
        aceleracion_ia: float = 240.0,
        max_velocidad: float = 260.0,
        amortiguacion: float = 1.0,
    ):
        super().__init__()
        self.image = sprite
        radio = min(sprite.get_width(), sprite.get_height()) * 0.45
        seg_inicial = calcular_segmento(float(x_inicial), float(y_inicial), ancho_mundo, alto_mundo)
        self.estado = EstadoCuerpo(
            x=float(x_inicial),
            y=float(y_inicial),
            vx=0.0,
            vy=0.0,
            radio=radio,
            segmento=seg_inicial,
        )
        self.rect = self.image.get_rect(center=(round(self.estado.x), round(self.estado.y)))

        self.aceleracion_ia = aceleracion_ia
        self.max_velocidad = max_velocidad
        self.amortiguacion = amortiguacion
        self.ancho_mundo = ancho_mundo
        self.alto_mundo = alto_mundo

    def _calcular_aceleracion_objetivo(self, objetivo: EstadoCuerpo | None) -> tuple[float, float]:
        if objetivo is None:
            return 0.0, 0.0
        dx = objetivo.x - self.estado.x
        dy = objetivo.y - self.estado.y

        if abs(dx) > self.ancho_mundo * 0.5:
            dx -= math.copysign(self.ancho_mundo, dx)
        if abs(dy) > self.alto_mundo * 0.5:
            dy -= math.copysign(self.alto_mundo, dy)

        dist = math.hypot(dx, dy)
        if dist == 0:
            return 0.0, 0.0
        return (dx / dist) * self.aceleracion_ia, (dy / dist) * self.aceleracion_ia

    def update(self, dt: float, objetivo_estado: EstadoCuerpo | None = None):
        ax, ay = self._calcular_aceleracion_objetivo(objetivo_estado)
        self.estado = paso_euler_implicito(
            estado=self.estado,
            dt=dt,
            ax_nueva=ax,
            ay_nueva=ay,
            max_velocidad=self.max_velocidad,
            amortiguacion=self.amortiguacion,
            envolver=True,
            ancho_mundo=self.ancho_mundo,
            alto_mundo=self.alto_mundo,
        )
        self.rect.center = (round(self.estado.x), round(self.estado.y))