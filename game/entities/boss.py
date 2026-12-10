import pygame
import random
from engines.physics_engine import EstadoCuerpo, calcular_segmento, paso_euler_implicito


class Jefe(pygame.sprite.Sprite):
    def __init__(self, x, y, ancho_mundo, alto_mundo, oleada):
        super().__init__()
        self.ancho_mundo = ancho_mundo
        self.alto_mundo = alto_mundo
        self.oleada = oleada
        
        tamano_base = 100 + (oleada // 5) * 20
        self.image = pygame.Surface((tamano_base, tamano_base), pygame.SRCALPHA)
        
        centro = tamano_base // 2
        pygame.draw.circle(self.image, (180, 30, 30), (centro, centro), centro - 2)
        pygame.draw.circle(self.image, (255, 80, 80), (centro, centro), centro - 10, 3)
        pygame.draw.circle(self.image, (255, 255, 0), (centro - 20, centro - 10), 8)
        pygame.draw.circle(self.image, (255, 255, 0), (centro + 20, centro - 10), 8)
        pygame.draw.circle(self.image, (0, 0, 0), (centro - 20, centro - 10), 4)
        pygame.draw.circle(self.image, (0, 0, 0), (centro + 20, centro - 10), 4)
        
        self.rect = self.image.get_rect(center=(int(x), int(y)))
        
        radio = tamano_base * 0.45
        seg_inicial = calcular_segmento(x, y, ancho_mundo, alto_mundo)
        self.estado = EstadoCuerpo(
            x=float(x), y=float(y),
            vx=random.uniform(-50, 50),
            vy=random.uniform(-50, 50),
            radio=radio,
            segmento=seg_inicial,
        )
        
        self.vida_max = 5 + (oleada // 5) * 2
        self.vida = self.vida_max
        self.max_velocidad = 150.0
    
    def update(self, dt, jugador_estado=None):
        self.estado = paso_euler_implicito(
            estado=self.estado, dt=dt,
            ax_nueva=0.0, ay_nueva=0.0,
            max_velocidad=self.max_velocidad,
            amortiguacion=0.0,
            envolver=True,
            ancho_mundo=self.ancho_mundo,
            alto_mundo=self.alto_mundo,
        )
        self.rect.center = (round(self.estado.x), round(self.estado.y))
    
    def recibir_dano(self):
        self.vida -= 1
        self.image.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
        return self.vida <= 0
    
    def draw_barra_vida(self, pantalla):
        ancho_barra = 300
        alto_barra = 20
        x = (self.ancho_mundo - ancho_barra) // 2
        y = 60
        
        pygame.draw.rect(pantalla, (50, 50, 50), (x, y, ancho_barra, alto_barra))
        vida_ancho = int(ancho_barra * (self.vida / self.vida_max))
        color = (255, 50, 50) if self.vida > self.vida_max * 0.3 else (255, 0, 0)
        pygame.draw.rect(pantalla, color, (x, y, vida_ancho, alto_barra))
        pygame.draw.rect(pantalla, (255, 255, 255), (x, y, ancho_barra, alto_barra), 2)
        
        font = pygame.font.SysFont("arial", 16, bold=True)
        texto = font.render(f"JEFE FINAL - Oleada {self.oleada}", True, (255, 255, 255))
        pantalla.blit(texto, (x, y - 20))