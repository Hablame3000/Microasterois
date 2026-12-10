"""Clase base para todas las entidades espaciales."""
import pygame
from engines.physics_engine import PhysicsEngine


class BaseEntity(pygame.sprite.Sprite):
    """Sprite base con posición vectorial, velocidad, aceleración y rotación."""

    def __init__(self, pos: tuple[float, float], radius: float = 16.0):
        super().__init__()
        self.pos = pygame.math.Vector2(pos)
        self.vel = pygame.math.Vector2(0, 0)
        self.acc = pygame.math.Vector2(0, 0)
        self.angle = 0.0  # 0 grados apunta hacia arriba (0, -1)
        self.radius = radius

        self.base_image = pygame.Surface((int(radius * 2), int(radius * 2)), pygame.SRCALPHA)
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        self.mask = pygame.mask.from_surface(self.image)

    def get_forward_vector(self) -> pygame.math.Vector2:
        """Devuelve el vector unitario según la orientación actual."""
        return pygame.math.Vector2(0, -1).rotate(-self.angle)

    def sync_transform(self) -> None:
        """Actualiza rotación visual, rectángulo y máscara de colisión."""
        self.image = pygame.transform.rotozoom(self.base_image, self.angle, 1.0)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        self.mask = pygame.mask.from_surface(self.image)

    def update(self, dt: float) -> None:
        PhysicsEngine.apply_semi_implicit_euler(self, dt)
        PhysicsEngine.wrap_around(self)
        self.sync_transform()
