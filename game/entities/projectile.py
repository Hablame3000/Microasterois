import pygame
from engines.physics_engine import EstadoCuerpo, calcular_segmento, paso_euler_implicito


class Bala(pygame.sprite.Sprite):
    def __init__(
        self,
        x_inicial: float,
        y_inicial: float,
        vx_inicial: float,
        vy_inicial: float,
        sprite: pygame.Surface,
        ancho_mundo: int,
        alto_mundo: int,
        tiempo_vida: float = 1.2,
    ):
        super().__init__()
        self.image = sprite
        radio = max(2.0, min(sprite.get_width(), sprite.get_height()) * 0.5)
        seg_inicial = calcular_segmento(float(x_inicial), float(y_inicial), ancho_mundo, alto_mundo)
        self.estado = EstadoCuerpo(
            x=float(x_inicial),
            y=float(y_inicial),
            vx=float(vx_inicial),
            vy=float(vy_inicial),
            ax=0.0,
            ay=0.0,
            radio=radio,
            segmento=seg_inicial,
        )
        self.rect = self.image.get_rect(center=(round(self.estado.x), round(self.estado.y)))
        self.ancho_mundo = ancho_mundo
        self.alto_mundo = alto_mundo
        self.tiempo_restante = tiempo_vida

    def update(self, dt: float):
        self.tiempo_restante -= dt
        if self.tiempo_restante <= 0:
            self.kill()
            return

        self.estado = paso_euler_implicito(
            estado=self.estado,
            dt=dt,
            ax_nueva=0.0,
            ay_nueva=0.0,
            max_velocidad=None,
            amortiguacion=0.0,
            envolver=False,
            ancho_mundo=self.ancho_mundo,
            alto_mundo=self.alto_mundo,
        )
        self.rect.center = (round(self.estado.x), round(self.estado.y))

        if (
            self.estado.x < -20
            or self.estado.x > self.ancho_mundo + 20
            or self.estado.y < -20
            or self.estado.y > self.alto_mundo + 20
        ):
            self.kill()