import pygame

class PlayerController:
    def leer_entrada(self, keys):
        rotacion = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            rotacion -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            rotacion += 1
        empuje = bool(keys[pygame.K_UP] or keys[pygame.K_w])
        disparar = bool(keys[pygame.K_SPACE])
        return rotacion, empuje, disparar