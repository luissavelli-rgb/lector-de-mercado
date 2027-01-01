"""python cuentas/pruebas/probar_publicaciones.py"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import publicaciones as P

ev = lambda f, pais, t, imp="High": {"date": f, "country": pais, "title": t, "impact": imp}
E = [ev("2027-01-08T08:30:00-05:00", "USD", "Non-Farm Employment Change"), ev("2027-01-08T08:30:00-05:00", "USD", "Unemployment Rate"), ev("2027-01-06T05:00:00-05:00", "EUR", "CPI Flash Estimate y/y"),
     ev("2027-01-06T14:00:00-05:00", "USD", "FOMC Meeting Minutes"), ev("2027-01-07T08:30:00-05:00", "NZD", "CPI q/q"), ev("2027-01-07T08:30:00-05:00", "USD", "CPI m/m", "Low"), ev("2027-01-03T08:30:00-05:00", "USD", "CPI m/m"), ev("2027-01-07T09:00:00-05:00", "USD", "Algo raro")]
t = P.publicacion(date(2027, 1, 4), E)[1]
assert "• Viernes, 8:30 a. m.: empleos nuevos y desempleo (EE. UU.)" in t and "• Miércoles, 2:00 p. m.: actas" in t and t.count("•") == 3 and t.index("Miércoles") < t.index("Viernes"), t
assert "•" not in P.publicacion(date(2027, 1, 4), None)[1]
fila = lambda f, r, n: [(f, r)] * n
sab = date(2027, 1, 9)
mala = P.semana(sab, fila("2027-01-05T13:00Z", "gano", 20) + fila("2027-01-06T13:00Z", "perdio", 20) + fila("2027-01-06T13:00Z", "sin_datos", 5) + fila("2027-01-04T04:59Z", "gano", 50) + fila("2027-01-09T05:00Z", "gano", 50))
assert "Acertaron: 20" in mala and "Fallaron: 20" in mala and "50 de cada 100" in mala and "semana mala" in mala, mala
assert "no asegura" in P.semana(sab, fila("2027-01-05T13:00Z", "gano", 30) + fila("2027-01-05T13:00Z", "perdio", 10))
assert "muy pocas" in P.semana(sab, fila("2027-01-05T13:00Z", "gano", 3))
assert P.publicacion(sab, None, None)[0] == "pregunta"
malo = re.compile(r"https?:|www\.|garanti|gana(rás)? (seguro|siempre)|\b3\d{9}\b", re.I)
vistos = []
for i in range(7 * 60):
    tipo, x, enlace = P.publicacion(date(2027, 1, 2) + timedelta(days=i), E)
    assert tipo in ("pregunta", "comentario") and 0 < len(x) <= 1000 and not malo.search(x) and (enlace is None or re.fullmatch(r"leccion-\d{1,2}", enlace)), x
    vistos.append(x)
for i in range(len(vistos) - 21):            # nada se repite en tres semanas, salvo el lunes sin noticias
    assert vistos[i] not in vistos[i + 1:i + 21] or vistos[i].startswith("Empieza la semana"), vistos[i]
assert len({n for n, _ in P.LECCIONES}) == 12
print("PUBLICACIONES BIEN")
