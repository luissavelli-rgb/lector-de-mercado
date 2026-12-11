"""Investigación: ¿los niveles FUERTES (máximo/mínimo de ayer, números redondos, niveles tocados 3+ veces,
rango asiático) dan rebotes o rupturas que superen el equilibrio de forma estable?

Reglas honestas:
- Solo se usa información disponible en ese momento (sin mirar el futuro).
- Entrada al cierre de la vela de 5 min que da la señal; resultado al cierre k velas después. Empate = pérdida.
- Casos que no se pisan (después de una señal se esperan k velas para contar otra del mismo tipo).
- Se mide en los primeros 2/3 del periodo (entreno) y se comprueba en el último 1/3 (prueba), que no se tocó.
"""
import numpy as np
import pandas as pd

VENC = {5: 1, 10: 2, 15: 3, 30: 6, 60: 12}
PASO_REDONDO = {"JPY": 0.5, "XAU": 10.0}


def wilson_lb(g, n, z=1.645):
    if n == 0:
        return 0.0
    p = g / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (c - m)


def _paso(inst):
    for k, v in PASO_REDONDO.items():
        if k in inst.upper():
            return v
    return 0.005


def niveles_por_vela(df, inst):
    """Para cada vela, los niveles fuertes conocidos ANTES de ella: dict tipo -> array de precios."""
    idx = df.index
    h, l, c = df.high.values, df.low.values, df.close.values
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    atr = pd.Series(tr).rolling(14, min_periods=5).mean().values
    dia = idx.normalize()
    # máximo / mínimo de ayer (día UTC anterior con velas)
    d = df.groupby(dia).agg(hi=("high", "max"), lo=("low", "min"))
    prev = d.shift(1)
    ayer_hi = prev.hi.reindex(dia).values
    ayer_lo = prev.lo.reindex(dia).values
    # rango asiático (00-07 UTC) de hoy, válido desde las 07 UTC
    asia = df[idx.hour < 7].groupby(dia[idx.hour < 7]).agg(hi=("high", "max"), lo=("low", "min"))
    asia_hi = asia.hi.reindex(dia).values
    asia_lo = asia.lo.reindex(dia).values
    asia_ok = idx.hour >= 7
    # pivotes (3 velas a cada lado), confirmados 3 velas después
    n = len(df)
    piv_t, piv_p = [], []
    for i in range(3, n - 3):
        if h[i] == h[i - 3:i + 4].max():
            piv_t.append(i + 3); piv_p.append(h[i])
        if l[i] == l[i - 3:i + 4].min():
            piv_t.append(i + 3); piv_p.append(l[i])
    piv_t, piv_p = np.array(piv_t), np.array(piv_p)
    toques = [np.array([])] * n
    actual = np.array([])
    for i in range(n):
        if i % 12 == 0 and not np.isnan(atr[i]):   # se recalcula cada hora
            sel = (piv_t <= i) & (piv_t > i - 288)
            pp = np.sort(piv_p[sel])
            tol = 0.25 * atr[i]
            niv = []
            j = 0
            while j < len(pp):
                k = j
                while k + 1 < len(pp) and pp[k + 1] - pp[j] <= 2 * tol:
                    k += 1
                if k - j + 1 >= 3:
                    niv.append(pp[j:k + 1].mean())
                j = k + 1
            actual = np.array(niv)
        toques[i] = actual
    paso = _paso(inst)
    return {"atr": atr, "ayer": (ayer_hi, ayer_lo), "asia": (asia_hi, asia_lo, asia_ok), "toques": toques, "paso": paso}


def senales(df, inst, horas=(7, 20)):
    """Lista de señales: (i, dir, tipo, familia) con dir +1 CALL / -1 PUT."""
    N = niveles_por_vela(df, inst)
    atr = N["atr"]
    h, l, c = df.high.values, df.low.values, df.close.values
    hora = df.index.hour
    out = []
    for i in range(300, len(df)):
        if not (horas[0] <= hora[i] < horas[1]) or np.isnan(atr[i]):
            continue
        m = 0.25 * atr[i]
        pc = c[i - 1]
        cand = []
        a_hi, a_lo = N["ayer"][0][i], N["ayer"][1][i]
        if not np.isnan(a_hi):
            cand += [("ayer", a_hi), ("ayer", a_lo)]
        if N["asia"][2][i] and not np.isnan(N["asia"][0][i]):
            cand += [("asia", N["asia"][0][i]), ("asia", N["asia"][1][i])]
        p = N["paso"]
        base = np.floor(pc / p) * p
        cand += [("redondo", base), ("redondo", base + p)]
        cand += [("toques3", x) for x in N["toques"][i]]
        vistos = set()
        for tipo, L in cand:
            if abs(pc - L) > 3 * atr[i]:
                continue
            if pc > L:   # soporte
                if l[i] <= L + m and c[i] > L:
                    ev = (+1, "rebote")
                elif c[i] < L - m:
                    ev = (-1, "ruptura")
                else:
                    continue
            else:        # resistencia
                if h[i] >= L - m and c[i] < L:
                    ev = (-1, "rebote")
                elif c[i] > L + m:
                    ev = (+1, "ruptura")
                else:
                    continue
            clave = (tipo, ev[1])
            if clave in vistos:
                continue
            vistos.add(clave)
            out.append((i, ev[0], tipo, ev[1]))
    return out


def medir(df, sen, frac_entreno=2 / 3):
    c = df.close.values
    n = len(df)
    corte = int(n * frac_entreno)
    filas = []
    grupos = {}
    for s in sen:
        grupos.setdefault((s[2], s[3]), []).append(s)
    for (tipo, fam), lista in grupos.items():
        for mins, k in VENC.items():
            res = {"entreno": [0, 0], "prueba": [0, 0]}
            ultimo = -10 ** 9
            for i, d, _, _ in lista:
                if i - ultimo < k or i + k >= n:
                    continue
                ultimo = i
                gana = (c[i + k] - c[i]) * d > 0
                parte = "entreno" if i < corte else "prueba"
                res[parte][0] += gana
                res[parte][1] += 1
            (ge, ne), (gp, npr) = res["entreno"], res["prueba"]
            filas.append({"tipo": tipo, "familia": fam, "min": mins, "n_entreno": ne,
                          "acierto_entreno": 100 * ge / ne if ne else np.nan, "n_prueba": npr,
                          "acierto_prueba": 100 * gp / npr if npr else np.nan,
                          "g_entreno": ge, "g_prueba": gp})
    return pd.DataFrame(filas)


def investigar(datos_por_mercado, equilibrio=54.1):
    """datos_por_mercado: {nombre: (inst, df5)}. Devuelve (tabla por mercado, tabla agrupada)."""
    tablas = []
    for nombre, (inst, df) in datos_por_mercado.items():
        t = medir(df, senales(df, inst))
        t.insert(0, "mercado", nombre)
        tablas.append(t)
    todo = pd.concat(tablas, ignore_index=True)
    todo["lb_prueba"] = [wilson_lb(g, n) for g, n in zip(todo.g_prueba, todo.n_prueba)]
    # 160 combinaciones por mercado: para pasar, en ENTRENO el límite bajo con z estricto debe superar el equilibrio
    todo["lb_entreno"] = [wilson_lb(g, n, z=3.0) for g, n in zip(todo.g_entreno, todo.n_entreno)]
    todo["pasa"] = (todo.lb_entreno > equilibrio) & (todo.acierto_prueba > equilibrio) & (todo.n_prueba >= 30)
    agr = todo.groupby(["tipo", "familia", "min"])[["g_entreno", "n_entreno", "g_prueba", "n_prueba"]].sum().reset_index()
    agr["acierto_entreno"] = 100 * agr.g_entreno / agr.n_entreno
    agr["acierto_prueba"] = 100 * agr.g_prueba / agr.n_prueba
    agr["lb_entreno"] = [wilson_lb(g, n, z=2.6) for g, n in zip(agr.g_entreno, agr.n_entreno)]
    agr["lb_prueba"] = [wilson_lb(g, n) for g, n in zip(agr.g_prueba, agr.n_prueba)]
    agr["pasa"] = (agr.lb_entreno > equilibrio) & (agr.acierto_prueba > equilibrio)
    return todo, agr
