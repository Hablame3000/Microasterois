import math
import random
import pygame
from engines.physics_engine import EstadoCuerpo, calcular_segmento, paso_euler_implicito
from enums.player_status import PlayerStatus
from entities.player_controller import PlayerController


class ParticulaEmpuje:
    """Partícula de fuego del motor"""
    def __init__(self, x, y, angulo):
        self.x = x
        self.y = y
        rad = math.radians(angulo + 180 + random.uniform(-20, 20))
        velocidad = random.uniform(80, 180)
        self.vx = math.cos(rad) * velocidad
        self.vy = math.sin(rad) * velocidad
        self.vida = random.uniform(0.2, 0.5)
        self.tamano = random.randint(2, 5)
        self.color = random.choice([(255, 100, 0), (255, 200, 0), (255, 50, 0)])

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vida -= dt

    def draw(self, pantalla):
        if self.vida > 0:
            alpha = max(0, int(255 * (self.vida / 0.5)))
            surf = pygame.Surface((self.tamano, self.tamano), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color, alpha), (self.tamano // 2, self.tamano // 2), self.tamano // 2)
            pantalla.blit(surf, (int(self.x), int(self.y)))


class Player(pygame.sprite.Sprite):
    def __init__(
        self,
        x_inicial: float,
        y_inicial: float,
        sprites: dict[str, pygame.Surface],
        ancho_mundo: int,
        alto_mundo: int,
        velocidad_giro: float = 240.0,
        aceleracion_empuje: float = 420.0,
        max_velocidad: float = 450.0,
        amortiguacion: float = 1.2,
    ):
        super().__init__()
        self.status = PlayerStatus.NORMAL
        self.controller = PlayerController()
        self.sprites = sprites
        self.sprite_base = sprites[self.status.value]
        self.image = self.sprite_base.copy()
        radio = min(self.sprite_base.get_width(), self.sprite_base.get_height()) * 0.45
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
        self.angulo = -90.0
        self.velocidad_giro = velocidad_giro
        self.aceleracion_empuje = aceleracion_empuje
        self.max_velocidad = max_velocidad
        self.amortiguacion = amortiguacion
        self.ancho_mundo = ancho_mundo
        self.alto_mundo = alto_mundo
        
        # ⚡ Power-ups (nuevos)
        self.tiene_escudo = False
        self.tiempo_escudo = 0.0
        self.tiene_triple = False
        self.tiempo_triple = 0.0
        self.tiene_velocidad = False
        self.tiempo_velocidad = 0.0
        
        # Partículas de empuje
        self.particulas_empuje = []

    def obtener_vector_frente(self) -> tuple[float, float]:
        rad = math.radians(self.angulo)
        return math.cos(rad), math.sin(rad)

    def update(self, dt: float, keys):
        import random
        rotacion, empuje, _ = self.controller.leer_entrada(keys)
        self.angulo = (self.angulo + rotacion * self.velocidad_giro * dt) % 360.0
        
        if empuje:
            fx, fy = self.obtener_vector_frente()
            ax, ay = fx * self.aceleracion_empuje, fy * self.aceleracion_empuje
            if self.status != PlayerStatus.INVULNERABLE:
                self.status = PlayerStatus.IMPULSANDO
            # Generar partículas de fuego
            tras_x = self.estado.x - fx * 20
            tras_y = self.estado.y - fy * 20
            for _ in range(3):
                self.particulas_empuje.append(ParticulaEmpuje(tras_x, tras_y, self.angulo))
        else:
            ax, ay = 0.0, 0.0
            if self.status == PlayerStatus.IMPULSANDO:
                self.status = PlayerStatus.NORMAL
        
        # Actualizar partículas de empuje
        for p in self.particulas_empuje:
            p.update(dt)
        self.particulas_empuje = [p for p in self.particulas_empuje if p.vida > 0]
        
        # Efecto de velocidad (power-up)
        if self.tiene_velocidad:
            ax *= 1.5
            ay *= 1.5
        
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
        self.sprite_base = self.sprites[self.status.value]
        self.image = pygame.transform.rotate(self.sprite_base, -self.angulo - 90.0)
        self.rect = self.image.get_rect(center=(round(self.estado.x), round(self.estado.y)))

    def draw_empuje(self, pantalla):
        """Dibuja las partículas de fuego del motor"""
        for p in self.particulas_empuje:
            p.draw(pantalla)