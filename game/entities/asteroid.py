import pygame
from engines.physics_engine import EstadoCuerpo, calcular_segmento, paso_euler_implicito


class Asteroide(pygame.sprite.Sprite):
    def __init__(
        self,
        x_inicial: float,
        y_inicial: float,
        vx_inicial: float,
        vy_inicial: float,
        sprite: pygame.Surface,
        ancho_mundo: int,
        alto_mundo: int,
        nivel: int = 3,
        max_velocidad: float = 300.0,
        radio_forzado: float = None,
    ):
        super().__init__()
        self.image = sprite
        self.nivel = nivel
        if radio_forzado is not None:
            radio = radio_forzado
            # Escalar la imagen según el radio
            tam = int(radio * 2)
            self.image = pygame.transform.scale(sprite, (tam, tam))
        else:
            radio = min(sprite.get_width(), sprite.get_height()) * 0.45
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
        self.max_velocidad = max_velocidad
        self.ancho_mundo = ancho_mundo
        self.alto_mundo = alto_mundo

    def update(self, dt: float):
        self.estado = paso_euler_implicito(
            estado=self.estado,
            dt=dt,
            ax_nueva=0.0,
            ay_nueva=0.0,
            max_velocidad=self.max_velocidad,
            amortiguacion=0.0,
            envolver=True,
            ancho_mundo=self.ancho_mundo,
            alto_mundo=self.alto_mundo,
        )
        self.rect.center = (round(self.estado.x), round(self.estado.y))