from collections import defaultdict
from dataclasses import dataclass
import math

NUM_SEGMENTOS = 8
COLUMNAS_GRID = 4
FILAS_GRID = 2

@dataclass
class EstadoCuerpo:
    x: float
    y: float
    vx: float
    vy: float
    ax: float = 0.0
    ay: float = 0.0
    radio: float = 16.0
    segmento: int = 0


def envolver_posicion(x: float, y: float, ancho: float, alto: float) -> tuple[float, float]:
    return x % ancho, y % alto


def limitar_velocidad(vx: float, vy: float, max_velocidad: float | None) -> tuple[float, float]:
    if max_velocidad is None or max_velocidad <= 0:
        return vx, vy
    rapidez = math.hypot(vx, vy)
    if rapidez > max_velocidad and rapidez > 0:
        factor = max_velocidad / rapidez
        return vx * factor, vy * factor
    return vx, vy


def calcular_segmento(x: float, y: float, ancho: float, alto: float) -> int:
    """Divide la pantalla (ancho x alto) en 8 segmentos (4x2) y retorna el indice 0..7."""
    ancho_seg = ancho / COLUMNAS_GRID
    alto_seg = alto / FILAS_GRID

    x_acotada = min(max(x, 0.0), max(0.0, ancho - 1e-6))
    y_acotada = min(max(y, 0.0), max(0.0, alto - 1e-6))

    col = min(COLUMNAS_GRID - 1, int(x_acotada // ancho_seg))
    fila = min(FILAS_GRID - 1, int(y_acotada // alto_seg))
    return fila * COLUMNAS_GRID + col


def paso_euler_implicito(
    estado: EstadoCuerpo,
    dt: float,
    ax_nueva: float | None = None,
    ay_nueva: float | None = None,
    max_velocidad: float | None = None,
    amortiguacion: float = 0.0,
    envolver: bool = True,
    ancho_mundo: float = 800.0,
    alto_mundo: float = 600.0,
) -> EstadoCuerpo:
    """
    Calcula velocidad y posicion usando Euler implicito y asigna el segmento (0..7):
      v_{t+dt} = v_t + a_{t+dt} * dt
      x_{t+dt} = x_t + v_{t+dt} * dt
    """
    if dt <= 0:
        return estado

    ax = estado.ax if ax_nueva is None else ax_nueva
    ay = estado.ay if ay_nueva is None else ay_nueva

    vx_sig = estado.vx + ax * dt
    vy_sig = estado.vy + ay * dt

    if amortiguacion > 0.0:
        factor = 1.0 / (1.0 + amortiguacion * dt)
        vx_sig *= factor
        vy_sig *= factor

    vx_sig, vy_sig = limitar_velocidad(vx_sig, vy_sig, max_velocidad)

    x_sig = estado.x + vx_sig * dt
    y_sig = estado.y + vy_sig * dt

    if envolver:
        x_sig, y_sig = envolver_posicion(x_sig, y_sig, ancho_mundo, alto_mundo)

    seg_actual = calcular_segmento(x_sig, y_sig, ancho_mundo, alto_mundo)

    return EstadoCuerpo(
        x=x_sig,
        y=y_sig,
        vx=vx_sig,
        vy=vy_sig,
        ax=ax,
        ay=ay,
        radio=estado.radio,
        segmento=seg_actual,
    )


def agrupar_por_segmentos(
    cuerpos: list[tuple[object, EstadoCuerpo]],
) -> dict[int, list[tuple[object, EstadoCuerpo]]]:
    """Agrupa las entidades y su EstadoCuerpo en cada uno de los 8 segmentos."""
    sectores: dict[int, list[tuple[object, EstadoCuerpo]]] = defaultdict(list)
    for entidad, estado in cuerpos:
        sectores[estado.segmento].append((entidad, estado))
    return sectores


def obtener_pares_en_mismo_segmento(
    cuerpos: list[tuple[object, EstadoCuerpo]],
) -> list[tuple[object, EstadoCuerpo, object, EstadoCuerpo]]:
    """Devuelve solo los pares de entidades que estan en el mismo segmento de los 8."""
    sectores = agrupar_por_segmentos(cuerpos)
    pares = []
    for lista in sectores.values():
        n = len(lista)
        for i in range(n):
            ent_a, est_a = lista[i]
            for j in range(i + 1, n):
                ent_b, est_b = lista[j]
                pares.append((ent_a, est_a, ent_b, est_b))
    return pares