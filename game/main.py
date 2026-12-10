import pygame
import random
import os
import math
from settings import ANCHO_VENTANA, ALTO_VENTANA, FPS
from entities.asteroid import Asteroide
from entities.projectile import Bala
from entities.player import Player
from entities.star import CampoEstrellas
from entities.powerup import PowerUp, crear_powerup_aleatorio, POWERUP_ESCUDO, POWERUP_TRIPLE, POWERUP_VELOCIDAD, POWERUP_VIDA, COLORES_POWERUP
from entities.boss import Jefe
from enums.player_status import PlayerStatus
from engines.collider_engine import resolver_colisiones_por_segmento
from media.music_controller import MusicController
from media.media_provider import crear_sprite_circulo, cargar_y_escalar, cargar_y_escalar_tolerante, cargar_fondo
from sonidos import GestorSonidos
from estadisticas import Estadisticas

# Estados del juego
ESTADO_MENU = "menu"
ESTADO_JUGANDO = "jugando"
ESTADO_GAME_OVER = "game_over"
ESTADO_INSTRUCCIONES = "instrucciones"
ESTADO_PAUSA = "pausa"
ESTADO_ESTADISTICAS = "estadisticas"

VIDAS_INICIALES = 3
ARCHIVO_RECORD = "record.txt"


class Particula:
    def __init__(self, x, y, tipo="explosion"):
        self.x = x
        self.y = y
        angulo = random.uniform(0, 360)
        if tipo == "explosion":
            velocidad = random.uniform(100, 350)
            self.vida = random.uniform(0.5, 1.5)
            self.tamano = random.randint(3, 7)
            self.color = random.choice([(255, 200, 50), (255, 100, 30), (255, 50, 50), (255, 255, 100)])
        else:
            velocidad = random.uniform(50, 200)
            self.vida = random.uniform(0.3, 0.8)
            self.tamano = random.randint(2, 4)
            self.color = (255, 220, 100)
        rad = pygame.math.Vector2(1, 0).rotate(angulo)
        self.vx = rad.x * velocidad
        self.vy = rad.y * velocidad

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vida -= dt

    def draw(self, pantalla):
        if self.vida > 0:
            alpha = max(0, int(255 * (self.vida / 1.5)))
            surf = pygame.Surface((self.tamano, self.tamano), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color, alpha), (self.tamano // 2, self.tamano // 2), self.tamano // 2)
            pantalla.blit(surf, (int(self.x), int(self.y)))


def dibujar_corazones(pantalla, vidas, x, y, tamano=25):
    for i in range(vidas):
        cx = x + i * (tamano + 8)
        cy = y
        color = (255, 50, 50)
        pygame.draw.circle(pantalla, color, (cx - tamano // 4, cy), tamano // 3)
        pygame.draw.circle(pantalla, color, (cx + tamano // 4, cy), tamano // 3)
        puntos = [(cx - tamano // 2, cy), (cx + tamano // 2, cy), (cx, cy + tamano // 2)]
        pygame.draw.polygon(pantalla, color, puntos)


def guardar_record(puntos):
    record_actual = cargar_record()
    if puntos > record_actual:
        with open(ARCHIVO_RECORD, "w") as f:
            f.write(str(puntos))
        return True
    return False


def cargar_record():
    if os.path.exists(ARCHIVO_RECORD):
        try:
            with open(ARCHIVO_RECORD, "r") as f:
                return int(f.read().strip())
        except:
            return 0
    return 0


def crear_asteroides(cantidad, sprite_meteoro, ancho, alto):
    grupo = pygame.sprite.Group()
    for _ in range(cantidad):
        x = random.uniform(100, ancho - 100)
        y = random.uniform(100, alto - 100)
        while abs(x - ancho / 2) < 150 and abs(y - alto / 2) < 150:
            x = random.uniform(100, ancho - 100)
            y = random.uniform(100, alto - 100)
        vx = random.uniform(-100, 100)
        vy = random.uniform(-100, 100)
        grupo.add(Asteroide(x, y, vx, vy, sprite_meteoro, ancho, alto, nivel=3))
    return grupo


def mostrar_menu(pantalla, fondo, fuente_titulo, fuente_opcion, estrellas, musica_ctrl):
    seleccion = 0
    opciones = ["Jugar", "Instrucciones", "Salir"]
    record = cargar_record()
    musica_ctrl.reproducir("menu")
    
    while True:
        dt = 0.016
        estrellas.update(dt)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP:
                    seleccion = (seleccion - 1) % len(opciones)
                elif evento.key == pygame.K_DOWN:
                    seleccion = (seleccion + 1) % len(opciones)
                elif evento.key == pygame.K_RETURN:
                    return opciones[seleccion]
                elif evento.key == pygame.K_ESCAPE:
                    return "Salir"
        pantalla.blit(fondo, (0, 0))
        estrellas.draw(pantalla)
        titulo = fuente_titulo.render("MICROASTEROIS", True, (255, 255, 255))
        titulo_rect = titulo.get_rect(center=(ANCHO_VENTANA // 2, 120))
        pantalla.blit(titulo, titulo_rect)
        sub = fuente_opcion.render("Euler Implícito y 8 Segmentos", True, (150, 150, 200))
        sub_rect = sub.get_rect(center=(ANCHO_VENTANA // 2, 170))
        pantalla.blit(sub, sub_rect)
        record_texto = fuente_opcion.render(f"Récord: {record}", True, (255, 220, 100))
        record_rect = record_texto.get_rect(center=(ANCHO_VENTANA // 2, 220))
        pantalla.blit(record_texto, record_rect)
        for i, opcion in enumerate(opciones):
            color = (255, 220, 100) if i == seleccion else (180, 180, 180)
            texto = fuente_opcion.render(f"> {opcion} <" if i == seleccion else opcion, True, color)
            texto_rect = texto.get_rect(center=(ANCHO_VENTANA // 2, 300 + i * 60))
            pantalla.blit(texto, texto_rect)
        ayuda = fuente_opcion.render("Usa ↑↓ para navegar, ENTER para seleccionar", True, (120, 120, 120))
        ayuda_rect = ayuda.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA - 50))
        pantalla.blit(ayuda, ayuda_rect)
        pygame.display.flip()


def mostrar_instrucciones(pantalla, fondo, fuente_titulo, fuente_opcion):
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.KEYDOWN:
                return True
        pantalla.blit(fondo, (0, 0))
        titulo = fuente_titulo.render("INSTRUCCIONES", True, (255, 255, 255))
        titulo_rect = titulo.get_rect(center=(ANCHO_VENTANA // 2, 60))
        pantalla.blit(titulo, titulo_rect)
        instrucciones = [
            "← → : Rotar la nave",
            "↑ : Impulsar / Avanzar",
            "ESPACIO : Disparar",
            "P : Pausar el juego",
            "",
            "POWER-UPS:",
            "  🛡 Azul: Escudo temporal",
            "  ⚡ Rojo: Disparo triple",
            "  💨 Verde: Velocidad extra",
            "  ❤ Rosa: Vida extra",
            "",
            "PUNTUACIÓN:",
            "  • Asteroide grande: 20 pts",
            "  • Asteroide mediano: 50 pts",
            "  • Asteroide pequeño: 100 pts",
            "",
            "¡Cada 5 oleadas aparece un JEFE FINAL!",
            "",
            "Presiona cualquier tecla para volver",
        ]
        for i, linea in enumerate(instrucciones):
            if i in [5, 6, 7, 8, 9]:
                color = (100, 200, 255)
            elif i in [11, 12, 13, 14]:
                color = (255, 220, 100)
            elif i == 16:
                color = (255, 100, 100)
            else:
                color = (200, 200, 200)
            texto = fuente_opcion.render(linea, True, color)
            texto_rect = texto.get_rect(center=(ANCHO_VENTANA // 2, 110 + i * 25))
            pantalla.blit(texto, texto_rect)
        pygame.display.flip()


def mostrar_game_over(pantalla, fondo, fuente_titulo, fuente_opcion, puntos, nuevo_record):
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    return "reiniciar"
                elif evento.key == pygame.K_ESCAPE:
                    return "estadisticas"
        pantalla.blit(fondo, (0, 0))
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        pantalla.blit(overlay, (0, 0))
        titulo = fuente_titulo.render("GAME OVER", True, (255, 50, 50))
        titulo_rect = titulo.get_rect(center=(ANCHO_VENTANA // 2, 180))
        pantalla.blit(titulo, titulo_rect)
        puntos_texto = fuente_opcion.render(f"Puntuación: {puntos}", True, (255, 220, 100))
        puntos_rect = puntos_texto.get_rect(center=(ANCHO_VENTANA // 2, 270))
        pantalla.blit(puntos_texto, puntos_rect)
        if nuevo_record:
            record_msg = fuente_opcion.render("¡NUEVO RÉCORD!", True, (255, 255, 100))
            record_rect = record_msg.get_rect(center=(ANCHO_VENTANA // 2, 320))
            pantalla.blit(record_msg, record_rect)
        reiniciar = fuente_opcion.render("ENTER: Jugar de nuevo", True, (200, 200, 200))
        reiniciar_rect = reiniciar.get_rect(center=(ANCHO_VENTANA // 2, 380 if nuevo_record else 350))
        pantalla.blit(reiniciar, reiniciar_rect)
        stats = fuente_opcion.render("ESC: Ver estadísticas", True, (200, 200, 200))
        stats_rect = stats.get_rect(center=(ANCHO_VENTANA // 2, 430 if nuevo_record else 400))
        pantalla.blit(stats, stats_rect)
        pygame.display.flip()


def mostrar_estadisticas(pantalla, fondo, fuente_titulo, fuente_opcion, estadisticas):
    """Muestra pantalla de estadísticas detalladas"""
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "salir"
            if evento.type == pygame.KEYDOWN:
                return "menu"
        pantalla.blit(fondo, (0, 0))
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        pantalla.blit(overlay, (0, 0))
        titulo = fuente_titulo.render("ESTADÍSTICAS", True, (255, 220, 100))
        titulo_rect = titulo.get_rect(center=(ANCHO_VENTANA // 2, 60))
        pantalla.blit(titulo, titulo_rect)
        lineas = estadisticas.generar_texto()
        for i, (texto, color) in enumerate(lineas):
            if i == 0:
                fuente = fuente_titulo
                tam = 36
            else:
                fuente = fuente_opcion
                tam = 22
            render = fuente.render(texto, True, color)
            render_rect = render.get_rect(center=(ANCHO_VENTANA // 2, 130 + i * 28))
            pantalla.blit(render, render_rect)
        ayuda = fuente_opcion.render("Presiona cualquier tecla para volver al menú", True, (150, 150, 150))
        ayuda_rect = ayuda.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA - 40))
        pantalla.blit(ayuda, ayuda_rect)
        pygame.display.flip()


def mostrar_pausa(pantalla, fondo, fuente_titulo, fuente_opcion):
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "salir"
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_p or evento.key == pygame.K_ESCAPE:
                    return "continuar"
        pantalla.blit(fondo, (0, 0))
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        pantalla.blit(overlay, (0, 0))
        titulo = fuente_titulo.render("PAUSA", True, (255, 255, 255))
        titulo_rect = titulo.get_rect(center=(ANCHO_VENTANA // 2, ANCHO_VENTANA // 2 - 50))
        pantalla.blit(titulo, titulo_rect)
        ayuda = fuente_opcion.render("Presiona P o ESC para continuar", True, (200, 200, 200))
        ayuda_rect = ayuda.get_rect(center=(ANCHO_VENTANA // 2, ANCHO_VENTANA // 2 + 30))
        pantalla.blit(ayuda, ayuda_rect)
        pygame.display.flip()


def _manejar_choque(ent_a, ent_b, grupo_asteroides, grupo_powerups, vidas, sonidos, puntos, estadisticas, jugador=None):
    explosion = None
    game_over = False
    par = {type(ent_a), type(ent_b)}
    
    if par == {Bala, Asteroide}:
        bala = ent_a if isinstance(ent_a, Bala) else ent_b
        asteroide = ent_b if bala is ent_a else ent_a
        bala.kill()
        sonidos.reproducir_explosion()
        estadisticas.registrar_acierto(asteroide.nivel)
        if asteroide.nivel == 3:
            puntos += 20
        elif asteroide.nivel == 2:
            puntos += 50
        else:
            puntos += 100
        if asteroide.nivel > 1:
            nuevo_nivel = asteroide.nivel - 1
            nuevo_radio = asteroide.estado.radio * 0.6
            for _ in range(2):
                offset_x = random.uniform(-80, 80)
                offset_y = random.uniform(-80, 80)
                nueva_x = (asteroide.estado.x + offset_x) % ANCHO_VENTANA
                nueva_y = (asteroide.estado.y + offset_y) % ALTO_VENTANA
                vx = random.uniform(-150, 150)
                vy = random.uniform(-150, 150)
                grupo_asteroides.add(Asteroide(nueva_x, nueva_y, vx, vy, asteroide.image, ANCHO_VENTANA, ALTO_VENTANA, nivel=nuevo_nivel, radio_forzado=nuevo_radio))
        asteroide.kill()
        # Chance de soltar power-up (15%)
        if random.random() < 0.15:
            grupo_powerups.add(crear_powerup_aleatorio(ANCHO_VENTANA, ALTO_VENTANA))
    
    elif par == {Bala, Jefe}:
        bala = ent_a if isinstance(ent_a, Bala) else ent_b
        jefe = ent_b if bala is ent_a else ent_a
        bala.kill()
        sonidos.reproducir_explosion()
        estadisticas.disparos_acertados += 1
        if jefe.recibir_dano():
            # Jefe murió
            explosion = (jefe.estado.x, jefe.estado.y)
            puntos += 500
            estadisticas.registrar_jefe()
            jefe.kill()
            # Soltar varios power-ups
            for _ in range(3):
                grupo_powerups.add(crear_powerup_aleatorio(ANCHO_VENTANA, ALTO_VENTANA))
    
    elif par == {Player, Asteroide}:
        jugador = ent_a if isinstance(ent_a, Player) else ent_b
        if jugador.status != PlayerStatus.INVULNERABLE and not jugador.tiene_escudo:
            explosion = (jugador.estado.x, jugador.estado.y)
            sonidos.reproducir_explosion()
            estadisticas.registrar_vida_perdida()
            vidas -= 1
            if vidas <= 0:
                game_over = True
            else:
                jugador.estado.x = ANCHO_VENTANA * 0.5
                jugador.estado.y = ALTO_VENTANA * 0.5
                jugador.estado.vx = 0.0
                jugador.estado.vy = 0.0
                jugador.status = PlayerStatus.INVULNERABLE
    
    elif par == {Player, PowerUp}:
        jugador = ent_a if isinstance(ent_a, Player) else ent_b
        powerup = ent_b if jugador is ent_a else ent_a
        powerup.kill()
        sonidos.reproducir_empuje()
        estadisticas.registrar_powerup()
        # Aplicar efecto
        if powerup.tipo == POWERUP_ESCUDO:
            jugador.tiene_escudo = True
            jugador.tiempo_escudo = 8.0
        elif powerup.tipo == POWERUP_TRIPLE:
            jugador.tiene_triple = True
            jugador.tiempo_triple = 10.0
        elif powerup.tipo == POWERUP_VELOCIDAD:
            jugador.tiene_velocidad = True
            jugador.tiempo_velocidad = 10.0
        elif powerup.tipo == POWERUP_VIDA:
            vidas = min(vidas + 1, 5)
    
    return vidas, puntos, explosion, game_over


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
    pygame.display.set_caption("Microasterois - Euler Implicito y 8 Segmentos")
    reloj = pygame.time.Clock()
    sonidos = GestorSonidos()
    musica_ctrl = MusicController()
    
    try:
        fuente_titulo = pygame.font.SysFont("arial", 60, bold=True)
        fuente_opcion = pygame.font.SysFont("arial", 24)
        fuente_puntos = pygame.font.SysFont("arial", 22, bold=True)
        fuente_small = pygame.font.SysFont("arial", 18)
    except:
        fuente_titulo = pygame.font.Font(None, 72)
        fuente_opcion = pygame.font.Font(None, 32)
        fuente_puntos = pygame.font.Font(None, 28)
        fuente_small = pygame.font.Font(None, 24)
    
    sprite_meteoro = cargar_y_escalar("Meteoro.png", 60, 60)
    sprite_nave = cargar_y_escalar_tolerante("Nave.png", 48, 48)
    sprite_bala = crear_sprite_circulo(4, (255, 240, 120))
    
    sprites_jugador = {
        PlayerStatus.NORMAL.value: sprite_nave,
        PlayerStatus.IMPULSANDO.value: sprite_nave,
        PlayerStatus.INVULNERABLE.value: sprite_nave,
    }
    
    fondo = cargar_fondo("Ambiente.png")
    fondo = pygame.transform.scale(fondo, (ANCHO_VENTANA, ALTO_VENTANA))
    estrellas = CampoEstrellas(ANCHO_VENTANA, ALTO_VENTANA, cantidad=150)
    
    estado_juego = ESTADO_MENU
    puntos = 0
    vidas = VIDAS_INICIALES
    jugador = None
    grupo_jugador = None
    grupo_balas = None
    grupo_asteroides = None
    grupo_powerups = None
    grupo_jefes = None
    particulas = []
    cooldown_disparo = 0.0
    tiempo_invulnerabilidad = 0.0
    nuevo_record = False
    oleada = 1
    estadisticas = Estadisticas()
    
    ejecutando = True
    while ejecutando:
        dt = reloj.tick(FPS) / 1000.0
        
        if estado_juego == ESTADO_MENU:
            resultado = mostrar_menu(pantalla, fondo, fuente_titulo, fuente_opcion, estrellas, musica_ctrl)
            if resultado is None:
                ejecutando = False
            elif resultado == "Jugar":
                estado_juego = ESTADO_JUGANDO
                musica_ctrl.reproducir("gameplay")
                puntos = 0
                vidas = VIDAS_INICIALES
                oleada = 1
                nuevo_record = False
                estadisticas.reset()
                jugador = Player(ANCHO_VENTANA * 0.5, ALTO_VENTANA * 0.5, sprites_jugador, ANCHO_VENTANA, ALTO_VENTANA)
                jugador.tiene_escudo = False
                jugador.tiene_triple = False
                jugador.tiene_velocidad = False
                grupo_jugador = pygame.sprite.GroupSingle(jugador)
                grupo_balas = pygame.sprite.Group()
                grupo_asteroides = crear_asteroides(3, sprite_meteoro, ANCHO_VENTANA, ALTO_VENTANA)
                grupo_powerups = pygame.sprite.Group()
                grupo_jefes = pygame.sprite.Group()
                particulas = []
                cooldown_disparo = 0.0
            elif resultado == "Instrucciones":
                mostrar_instrucciones(pantalla, fondo, fuente_titulo, fuente_opcion)
            elif resultado == "Salir":
                ejecutando = False
            continue
        
        if estado_juego == ESTADO_INSTRUCCIONES:
            mostrar_instrucciones(pantalla, fondo, fuente_titulo, fuente_opcion)
            estado_juego = ESTADO_MENU
            continue
        
        if estado_juego == ESTADO_PAUSA:
            resultado = mostrar_pausa(pantalla, fondo, fuente_titulo, fuente_opcion)
            if resultado == "salir":
                ejecutando = False
            elif resultado == "continuar":
                estado_juego = ESTADO_JUGANDO
            continue
        
        if estado_juego == ESTADO_ESTADISTICAS:
            resultado = mostrar_estadisticas(pantalla, fondo, fuente_titulo, fuente_opcion, estadisticas)
            if resultado == "salir":
                ejecutando = False
            elif resultado == "menu":
                estado_juego = ESTADO_MENU
            continue
        
        if estado_juego == ESTADO_GAME_OVER:
            for p in particulas:
                p.update(dt)
            particulas = [p for p in particulas if p.vida > 0]
            pantalla.blit(fondo, (0, 0))
            estrellas.draw(pantalla)
            for p in particulas:
                p.draw(pantalla)
            pygame.display.flip()
            resultado = mostrar_game_over(pantalla, fondo, fuente_titulo, fuente_opcion, puntos, nuevo_record)
            if resultado is None:
                ejecutando = False
            elif resultado == "reiniciar":
                estado_juego = ESTADO_JUGANDO
                musica_ctrl.reproducir("gameplay")
                puntos = 0
                vidas = VIDAS_INICIALES
                oleada = 1
                nuevo_record = False
                estadisticas.reset()
                jugador = Player(ANCHO_VENTANA * 0.5, ALTO_VENTANA * 0.5, sprites_jugador, ANCHO_VENTANA, ALTO_VENTANA)
                jugador.tiene_escudo = False
                jugador.tiene_triple = False
                jugador.tiene_velocidad = False
                grupo_jugador = pygame.sprite.GroupSingle(jugador)
                grupo_balas = pygame.sprite.Group()
                grupo_asteroides = crear_asteroides(3, sprite_meteoro, ANCHO_VENTANA, ALTO_VENTANA)
                grupo_powerups = pygame.sprite.Group()
                grupo_jefes = pygame.sprite.Group()
                particulas = []
                cooldown_disparo = 0.0
            elif resultado == "estadisticas":
                estadisticas.finalizar(oleada)
                estado_juego = ESTADO_ESTADISTICAS
            continue
        
        # ========== JUGANDO ==========
        cooldown_disparo = max(0.0, cooldown_disparo - dt)
        tiempo_invulnerabilidad = max(0.0, tiempo_invulnerabilidad - dt)
        if tiempo_invulnerabilidad <= 0.0 and jugador and jugador.status == PlayerStatus.INVULNERABLE:
            jugador.status = PlayerStatus.NORMAL
        
        # Actualizar timers de power-ups
        if jugador:
            if jugador.tiene_escudo:
                jugador.tiempo_escudo -= dt
                if jugador.tiempo_escudo <= 0:
                    jugador.tiene_escudo = False
            if jugador.tiene_triple:
                jugador.tiempo_triple -= dt
                if jugador.tiempo_triple <= 0:
                    jugador.tiene_triple = False
            if jugador.tiene_velocidad:
                jugador.tiempo_velocidad -= dt
                if jugador.tiempo_velocidad <= 0:
                    jugador.tiene_velocidad = False
        
        estrellas.update(dt)
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_p:
                    estado_juego = ESTADO_PAUSA
                elif evento.key == pygame.K_ESCAPE:
                    estado_juego = ESTADO_MENU
        
        keys = pygame.key.get_pressed()
        _, _, disparar = jugador.controller.leer_entrada(keys)
        
        if disparar and cooldown_disparo <= 0.0:
            estadisticas.registrar_disparo()
            fx, fy = jugador.obtener_vector_frente()
            rapidez_bala = 620.0
            
            if jugador.tiene_triple:
                # Disparo triple: 3 balas en abanico
                for angulo_offset in [-15, 0, 15]:
                    angulo_rad = math.radians(angulo_offset)
                    fx_rot = fx * math.cos(angulo_rad) - fy * math.sin(angulo_rad)
                    fy_rot = fx * math.sin(angulo_rad) + fy * math.cos(angulo_rad)
                    vx_bala = jugador.estado.vx + fx_rot * rapidez_bala
                    vy_bala = jugador.estado.vy + fy_rot * rapidez_bala
                    bx = jugador.estado.x + fx_rot * (jugador.estado.radio + 6.0)
                    by = jugador.estado.y + fy_rot * (jugador.estado.radio + 6.0)
                    grupo_balas.add(Bala(bx, by, vx_bala, vy_bala, sprite_bala, ANCHO_VENTANA, ALTO_VENTANA))
            else:
                vx_bala = jugador.estado.vx + fx * rapidez_bala
                vy_bala = jugador.estado.vy + fy * rapidez_bala
                bx = jugador.estado.x + fx * (jugador.estado.radio + 6.0)
                by = jugador.estado.y + fy * (jugador.estado.radio + 6.0)
                grupo_balas.add(Bala(bx, by, vx_bala, vy_bala, sprite_bala, ANCHO_VENTANA, ALTO_VENTANA))
            
            cooldown_disparo = 0.22
            sonidos.reproducir_disparo()
        
        _, empuje, _ = jugador.controller.leer_entrada(keys)
        if empuje and jugador.status != PlayerStatus.INVULNERABLE:
            sonidos.reproducir_empuje()
        
        jugador.update(dt, keys)
        
        for ast in grupo_asteroides:
            ast.update(dt)
        for bala in grupo_balas:
            bala.update(dt)
        for powerup in grupo_powerups:
            powerup.update(dt)
        for jefe in grupo_jefes:
            jefe.update(dt, jugador.estado)
        
        # Colisiones
        cuerpos_activos = [(jugador, jugador.estado)]
        cuerpos_activos.extend((ast, ast.estado) for ast in grupo_asteroides)
        cuerpos_activos.extend((bala, bala.estado) for bala in grupo_balas)
        cuerpos_activos.extend((jefe, jefe.estado) for jefe in grupo_jefes)
        cuerpos_activos.extend((p, p.estado) for p in grupo_powerups)
        
        for ent_a, ent_b in resolver_colisiones_por_segmento(cuerpos_activos):
            vidas, puntos, explosion, game_over = _manejar_choque(
                ent_a, ent_b, grupo_asteroides, grupo_powerups, vidas, sonidos, puntos, estadisticas, jugador
            )
            if explosion:
                for _ in range(50):
                    particulas.append(Particula(explosion[0], explosion[1], "explosion"))
                if game_over:
                    musica_ctrl.detener()
                    musica_ctrl.reproducir("gameover", loops=0)
                    if guardar_record(puntos):
                        nuevo_record = True
                    estadisticas.finalizar(oleada)
                    estado_juego = ESTADO_GAME_OVER
                else:
                    jugador.estado.x = ANCHO_VENTANA * 0.5
                    jugador.estado.y = ALTO_VENTANA * 0.5
                    jugador.estado.vx = 0.0
                    jugador.estado.vy = 0.0
                    jugador.status = PlayerStatus.INVULNERABLE
                    tiempo_invulnerabilidad = 2.0
        
        # Oleadas y jefe final
        oleada = 1 + (puntos // 200)
        if len(grupo_asteroides) == 0 and len(grupo_jefes) == 0 and estado_juego == ESTADO_JUGANDO:
            if oleada % 5 == 0 and oleada > 0:
                # Aparece jefe final
                grupo_jefes.add(Jefe(ANCHO_VENTANA // 2, 100, ANCHO_VENTANA, ALTO_VENTANA, oleada))
            else:
                grupo_asteroides = crear_asteroides(3 + (puntos // 200), sprite_meteoro, ANCHO_VENTANA, ALTO_VENTANA)
        
        # Dibujar
        pantalla.blit(fondo, (0, 0))
        estrellas.draw(pantalla)
        grupo_asteroides.draw(pantalla)
        grupo_balas.draw(pantalla)
        grupo_powerups.draw(pantalla)
        jugador.draw_empuje(pantalla)
        grupo_jugador.draw(pantalla)
        for jefe in grupo_jefes:
            jefe.draw_barra_vida(pantalla)
        for p in particulas:
            p.draw(pantalla)
        
        # HUD
        puntos_surf = fuente_puntos.render(f"Puntos: {puntos}", True, (255, 255, 255))
        pantalla.blit(puntos_surf, (20, 20))
        oleada_surf = fuente_puntos.render(f"Oleada: {oleada}", True, (255, 220, 100))
        pantalla.blit(oleada_surf, (ANCHO_VENTANA - 150, 20))
        dibujar_corazones(pantalla, vidas, 20, 55, tamano=20)
        
        # Indicadores de power-ups activos
        y_powerup = 90
        if jugador.tiene_escudo:
            txt = fuente_small.render(f"🛡 Escudo: {jugador.tiempo_escudo:.1f}s", True, (100, 200, 255))
            pantalla.blit(txt, (20, y_powerup))
            y_powerup += 22
        if jugador.tiene_triple:
            txt = fuente_small.render(f"⚡ Triple: {jugador.tiempo_triple:.1f}s", True, (255, 100, 100))
            pantalla.blit(txt, (20, y_powerup))
            y_powerup += 22
        if jugador.tiene_velocidad:
            txt = fuente_small.render(f"💨 Velocidad: {jugador.tiempo_velocidad:.1f}s", True, (100, 255, 100))
            pantalla.blit(txt, (20, y_powerup))
            y_powerup += 22
        
        if jugador.status == PlayerStatus.INVULNERABLE:
            if int(pygame.time.get_ticks() / 100) % 2 == 0:
                inv_surf = fuente_puntos.render("¡INVULNERABLE!", True, (120, 210, 255))
                pantalla.blit(inv_surf, (ANCHO_VENTANA // 2 - 80, 20))
        
        pygame.display.flip()
    
    pygame.quit()


if __name__ == "__main__":
    main()