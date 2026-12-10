import pygame
import random
import math
from engines.physics_engine import EstadoCuerpo, calcular_segmento


# Tipos de power-ups
POWERUP_ESCUDO = "escudo"
POWERUP_TRIPLE = "triple"
POWERUP_VELOCIDAD = "velocidad"
POWERUP_VIDA = "vida"

COLORES_POWERUP = {
    POWERUP_ESCUDO: (100, 200, 255),
    POWERUP_TRIPLE: (255, 100, 100),
    POWERUP_VELOCIDAD: (100, 255, 100),
    POWERUP_VIDA: (255, 100, 200),
}


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, tipo, ancho_mundo, alto_mundo):
        super().__init__()
        self.tipo = tipo
        self.ancho_mundo = ancho_mundo
        self.alto_mundo = alto_mundo
        self.radio = 20  # ← Aumentado de 15 a 20 para que sea más fácil agarrarlo
        self.vida = 10.0
        
        # Crear imagen
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        color = COLORES_POWERUP.get(tipo, (255, 255, 255))
        pygame.draw.circle(self.image, color, (20, 20), 18)
        pygame.draw.circle(self.image, (255, 255, 255), (20, 20), 18, 2)
        
        self.rect = self.image.get_rect(center=(int(x), int(y)))
        
        # ⭐ AGREGAR ESTADO (esto es lo que faltaba)
        seg_inicial = calcular_segmento(x, y, ancho_mundo, alto_mundo)
        self.estado = EstadoCuerpo(
            x=float(x),
            y=float(y),
            vx=0.0,
            vy=0.0,
            radio=float(self.radio),
            segmento=seg_inicial,
        )
        
        # Movimiento lento
        self.vx = random.uniform(-30, 30)
        self.vy = random.uniform(-30, 30)
        self.x = x
        self.y = y
    
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vida -= dt
        
        # Actualizar el estado también
        self.estado.x = self.x
        self.estado.y = self.y
        
        # Envolver en pantalla
        if self.x < 0:
            self.x = self.ancho_mundo
        elif self.x > self.ancho_mundo:
            self.x = 0
        if self.y < 0:
            self.y = self.alto_mundo
        elif self.y > self.alto_mundo:
            self.y = 0
        
        self.rect.center = (int(self.x), int(self.y))
    
    def draw(self, pantalla):
        if self.vida > 0:
            pantalla.blit(self.image, self.rect)
            # Indicador de tiempo restante
            barra_ancho = int(40 * (self.vida / 10.0))
            pygame.draw.rect(pantalla, (255, 255, 0), 
                           (self.rect.x, self.rect.y - 8, barra_ancho, 3))


def crear_powerup_aleatorio(ancho, alto):
    """Crea un power-up en posición aleatoria"""
    tipos = [POWERUP_ESCUDO, POWERUP_TRIPLE, POWERUP_VELOCIDAD, POWERUP_VIDA]
    tipo = random.choice(tipos)
    x = random.uniform(50, ancho - 50)
    y = random.uniform(50, alto - 50)
    return PowerUp(x, y, tipo, ancho, alto)