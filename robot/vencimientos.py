"""Qué vencimientos EXACTOS deja elegir Exnova en opciones binarias en este momento.

Igual que la web de Exnova (y la librería):
- "turbo": 1, 2, 3, 4 o 5 minutos, contados desde el próximo minuto cerrado (o el siguiente si faltan < 32,5 s).
- "binary": horas fijas cada 15 min (:00, :15, :30, :45) que estén a más de 5 min.

Las señales se probaron con un vencimiento exacto (por ejemplo 30 min desde la entrada). Si Exnova no tiene esa
hora exacta, NO se opera: cambiar el vencimiento sería operar algo que nunca se probó (misma regla que la app:
"si no lo ofrece, sáltala").
"""

TOLERANCIA_S = 0   # todas las horas están en minutos cerrados: o coincide, o no


def disponibles(ahora_ts: float, cuantos_15=12):
    """[(vence_ts, 'turbo'|'binary')] disponibles ahora."""
    base = int(ahora_ts // 60 * 60)
    primero = base + 60 if (base + 60 - ahora_ts) > 32.5 else base + 120
    out = [(primero + 60 * k, "turbo") for k in range(5)]
    t = base
    n = 0
    while n < cuantos_15:
        t += 60
        if (t // 60) % 15 == 0 and t - ahora_ts > 300:
            out.append((t, "binary"))
            n += 1
    return out


def elegir(ahora_ts: float, vence_ts: int):
    """('turbo'|'binary', vence_ts) si Exnova tiene exactamente esa hora; si no, None.
    Si la hora está en las dos listas (5 min que caen en :15, por ejemplo) se prefiere turbo, que es la de 1-5 min."""
    for t, opcion in disponibles(ahora_ts):
        if abs(t - vence_ts) <= TOLERANCIA_S:
            return opcion, int(t)
    return None
