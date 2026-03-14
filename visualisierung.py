"""Visualisierung-Modul.
Zeigt einfache Plots für Transferorbits (Hohmann/bi-elliptisch) und Energiekosten.
Kommentare sind auf Deutsch, Variablennamen bleiben Englisch (Aufgabenstil).
"""

import math
import matplotlib.pyplot as plt
from matplotlib import patches

from hilfefunktion import hohmann_delta_v, bi_delta_v


# pylint: disable=too-many-locals, too-many-arguments
def draw_orbit(start_planet, target_planet, phi_start, phi_target, orbit_type):
    """Zeichnet den Transferorbit als Linie mit Fokus-Formel (Sonne im Fokus).
    phi_start = Startwinkel), phi_target = Zielposition zum Startzeitpunkt.
    orbit_type = "hohmann" oder "bi".
    """
    # radien
    r1 = start_planet.radius
    r2 = target_planet.radius

    fig, ax = plt.subplots()

    # kreisbahnen (vereinfachte planetenorbits)
    c1 = patches.Circle((0, 0), r1, fill=False)
    c2 = patches.Circle((0, 0), r2, fill=False)
    ax.add_patch(c1)
    ax.add_patch(c2)

    # Halbellipse als linie
    def half_ellipse_line(rp, ra, phi_rot_deg, nu0, nu1, step_deg=1.0):
        a = (rp + ra) / 2.0            # große halbachse
        e = (ra - rp) / (ra + rp)      # exzentrizität
        pts_x, pts_y = [], []
        nu = nu0
        while nu <= nu1 + 1e-9:
            r = a * (1 - e * e) / (1 + e * math.cos(nu))
            x = r * math.cos(nu)
            y = r * math.sin(nu)
            ang = math.radians(phi_rot_deg)
            xr = x * math.cos(ang) - y * math.sin(ang)  # um phi_start drehen
            yr = x * math.sin(ang) + y * math.cos(ang)
            # getrennte statements (kein C0321)
            pts_x.append(xr)
            pts_y.append(yr)
            nu += math.radians(step_deg)
        # einfache linie
        ax.plot(pts_x, pts_y)

    # transfer
    if orbit_type == "hohmann":
        # peri=r1 → apo=r2
        half_ellipse_line(r1, r2, phi_start, 0.0, math.pi, 1.0)
    else:
        # bi-elliptisch: r1 → rb, dann rb → r2
        rb = 2.0 * r2
        half_ellipse_line(r1, rb, phi_start, 0.0, math.pi, 1.0)          # erste halbe
        half_ellipse_line(r2, rb, phi_start, math.pi, 2.0 * math.pi, 1.0)  # zweite halbe

    # marker: start (blau) und ziel (orange) zum startzeitpunkt
    xs = r1 * math.cos(math.radians(phi_start))
    ys = r1 * math.sin(math.radians(phi_start))
    ax.plot([xs], [ys], "o")

    xt = r2 * math.cos(math.radians(phi_target))
    yt = r2 * math.sin(math.radians(phi_target))
    ax.plot([xt], [yt], "o")


    # optik
    ax.set_aspect("equal", "box")
    ax.axis("off")
    return fig, ax


def plot_energy_costs(planets):
    """Zeichnet Energiekosten Δv als Funktion von r2/r1.
    Daten werden nach r2/r1 sortiert und dann verbunden.
    """
    ratios = []
    dv_h = []
    dv_b = []
    # daten sammeln
    for p1 in planets:
        for p2 in planets:
            if p1.name != p2.name:
                q = p2.radius / p1.radius
                ratios.append(q)
                dv_h.append(hohmann_delta_v(p1.radius, p2.radius))
                dv_b.append(bi_delta_v(p1.radius, p2.radius))

    # kombinieren und sortieren
    combined = list(zip(ratios, dv_h, dv_b))
    if combined:
        combined.sort(key=lambda x: x[0])
        sorted_ratios, sorted_h, sorted_b = zip(*combined)
    else:
        # leeres diagramm
        sorted_ratios, sorted_h, sorted_b = [], [], []

    fig, ax = plt.subplots()
    ax.plot(sorted_ratios, sorted_h, linestyle="-", marker="", label="Hohmann")
    ax.plot(sorted_ratios, sorted_b, linestyle="-", marker="", label="Bi-elliptisch")
    ax.set_xlabel("r2/r1")
    ax.set_ylabel("Delta v (AE/Jahr)")
    ax.set_title("Energiekosten in Abhängigkeit von r2/r1")
    ax.legend()
    ax.set_aspect("auto")
    return fig, ax
