import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np
import sympy as sp

# wybor
wzor_str = (
    input("Wzór funkcji [domyślnie: x^2 - 10*cos(2*pi*x) + x/5]: ").strip()
    or "x^2 - 10*cos(2*pi*x) + x/5"
)
a = float(input("Początek dziedziny a [domyślnie: -5]: ").strip() or -5)
b = float(input("Koniec dziedziny b [domyślnie: 5]: ").strip() or 5)
ekstremum = (
    input("Ekstremum (min / max) [domyślnie: min]: ").strip().lower() or "min"
)
algorytm = (
    input("Algorytm (hc = hill climbing / sa = wyżarzanie) [domyślnie: sa]: ")
    .strip()
    .lower()
    or "sa"
)

strategia = "geometryczna"
if algorytm == "sa":
  strategia = (
      input("Ochładzanie (geometryczna / liniowa) [domyślnie: geometryczna]: ")
      .strip()
      .lower()
      or "geometryczna"
  )

# parsowanie - sympy
wzor_czysty = wzor_str.split("=")[-1].strip().replace("^", "**")
x_sym = sp.Symbol("x")
f_lambd = sp.lambdify(x_sym, sp.sympify(wzor_czysty), "numpy")


def f(val):
  wynik = f_lambd(val)
  if np.ndim(val) > 0 and np.ndim(wynik) == 0:
    return np.full_like(val, float(wynik), dtype=float)
  return wynik


# kroki, algorytm, historia
kroki = 120
x_akt = np.random.uniform(a, b)
y_akt = float(f(x_akt))
best_x, best_y = x_akt, y_akt

historia = [(x_akt, y_akt, best_x, best_y, 25.0)]

if algorytm == "hc":
  krok = (b - a) * 0.02
  for _ in range(kroki):
    lewo = np.clip(x_akt - krok, a, b)
    prawo = np.clip(x_akt + krok, a, b)
    y_l, y_p = float(f(lewo)), float(f(prawo))

    if ekstremum == "min":
      kandydat_x, kandydat_y = (lewo, y_l) if y_l < y_p else (prawo, y_p)
      lepszy = kandydat_y < y_akt
    else:
      kandydat_x, kandydat_y = (lewo, y_l) if y_l > y_p else (prawo, y_p)
      lepszy = kandydat_y > y_akt

    if lepszy:
      x_akt, y_akt = kandydat_x, kandydat_y
      best_x, best_y = x_akt, y_akt

    historia.append((x_akt, y_akt, best_x, best_y, 0.0))

else:
  T_start = 25.0
  T = T_start
  for k in range(1, kroki + 1):
    if strategia == "liniowa":
      T = max(T_start * (1 - k / kroki), 1e-4)
    else:
      T = max(T * 0.95, 1e-4)

    zasieg = (b - a) * 0.5 * (T / T_start) + (b - a) * 0.01
    x_nowy = np.clip(x_akt + np.random.uniform(-zasieg, zasieg), a, b)
    y_nowy = float(f(x_nowy))

    delta = (y_nowy - y_akt) if ekstremum == "min" else (y_akt - y_nowy)

    if delta < 0 or np.random.rand() < np.exp(-delta / T):
      x_akt, y_akt = x_nowy, y_nowy
      if (ekstremum == "min" and y_akt < best_y) or (
          ekstremum == "max" and y_akt > best_y
      ):
        best_x, best_y = x_akt, y_akt

    historia.append((x_akt, y_akt, best_x, best_y, T))

# --- 4. WYNIK W KONSOLI I ANIMACJA ---
print(f"\n=== WYNIK ({algorytm.upper()} | {ekstremum}) ===")
print(f"Argument x = {best_x:.5f}, Wartość y = {best_y:.5f}")

fig, ax = plt.subplots(figsize=(9, 5))
x_os = np.linspace(a, b, 500)
ax.plot(x_os, f(x_os), label=f"f(x) = {wzor_str}", color="black", linewidth=1.5)

linia_akt = ax.axvline(x_akt, color="red", linestyle="-", alpha=0.7)
linia_best = ax.axvline(best_x, color="blue", linestyle="--", alpha=0.7)
(punkt_akt,) = ax.plot([], [], "ro", markersize=8, label="Aktualny krok")
(punkt_best,) = ax.plot(
    [], [], "b*", markersize=13, label="Najlepsze ekstremum"
)

ax.legend()
ax.grid(True, alpha=0.3)


def aktualizuj(nr_klatki):
  x, y, bx, by, temp = historia[nr_klatki]
  linia_akt.set_xdata([x, x])
  linia_best.set_xdata([bx, bx])
  punkt_akt.set_data([x], [y])
  punkt_best.set_data([bx], [by])
  info_t = f" | Temperatura = {temp:.2f}" if algorytm == "sa" else ""
  ax.set_title(
      f"Krok {nr_klatki}/{kroki}{info_t} | Best: x = {bx:.3f}, y = {by:.3f}"
  )
  return linia_akt, linia_best, punkt_akt, punkt_best


ani = animation.FuncAnimation(
    fig, aktualizuj, frames=len(historia), interval=60, repeat=False
)
plt.show()
