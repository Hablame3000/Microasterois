import pygame
import random


class Estrella:
    """Estrella de fondo animada"""
    def __init__(self, ancho, alto):
        self.x = random.uniform(0, ancho)
        self.y = random.uniform(0, alto)
        self.tamano = random.choice([1, 2, 3])
        self.velocidad = random.uniform(10, 30) * (self.tamano / 3)
        self.brillo = random.randint(150, 255)
        self.ancho = ancho
        self.alto = alto

    def update(self, dt):
        self.y += self.velocidad * dt
        if self.y > self.alto:
            self.y = 0
            self.x = random.uniform(0, self.ancho)

    def draw(self, pantalla):
        color = (self.brillo, self.brillo, self.brillo)
        pygame.draw.circle(pantalla, color, (int(self.x), int(self.y)), self.tamano)


class CampoEstrellas:
    """Grupo de estrellas de fondo"""
    def __init__(self, ancho, alto, cantidad=100):
        self.estrellas = [Estrella(ancho, alto) for _ in range(cantidad)]

    def update(self, dt):
        for estrella in self.estrellas:
            estrella.update(dt)

    def draw(self, pantalla):
        for estrella in self.estrellas:
            estrella.draw(pantalla)