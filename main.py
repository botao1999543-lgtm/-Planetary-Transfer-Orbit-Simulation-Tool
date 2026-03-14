"""
Hauptskript: Interaktive Berechnung von Hohmann- und bi-elliptischen Transfers.
Kommentare sind auf Deutsch, Variablennamen bleiben Englisch (Aufgabenstil).
"""
# pylint: disable=too-many-locals, too-many-statements, line-too-long, disable=unused-variable

import matplotlib.pyplot as plt

from filter import load_planets, filter_planets, find_planet
from hilfefunktion import hohmann_time, hohmann_delta_v, bi_time, bi_delta_v, required_phase, wait_time, relative_angle_after_time
from visualisierung import draw_orbit, plot_energy_costs


def main():
    """
    Hauptprogramm: Interaktive Abfrage von Start- und Zielplaneten,
    Berechnung der Hohmann- und bi-elliptischen Transfers
    sowie Visualisierung von Orbit und Energiekosten.
    """
    # Planeten einlesen und filtern
    planets = load_planets("planet_parameters.json")
    planets = filter_planets(planets)

    # Interaktive Eingabe
    while True:
        print("Bitte Namen des Startplaneten eingeben (z.B. Erde):")
        start_name = input().strip()
        print("Bitte Namen des Zielplaneten eingeben (z.B. Mars):")
        target_name = input().strip()
        print("Bitte Startwinkel in Grad eingeben (Ziel relativ zum Startplaneten):")
        try:
            phi_start = float(input().strip())
        except ValueError:   # präziser Fehler
            print("Ungültiger Winkel. Bitte erneut versuchen.")
            continue
        start_p = find_planet(start_name, planets)
        target_p = find_planet(target_name, planets)
        if start_p is None or target_p is None:
            print("Mindestens einer der Planeten wurde nicht gefunden. Bitte erneut versuchen.")
            continue
        if start_p.name == target_p.name:
            print("Start‑ und Zielplanet dürfen nicht identisch sein.")
            continue
        break
    # Radii und Perioden
    r1 = start_p.radius
    r2 = target_p.radius
    omega_start = 360 / start_p.period
    omega_target = 360 / target_p.period
    # Hohmann Berechnungen
    t_h = hohmann_time(r1, r2)
    phi_req_h = required_phase(r1, r2, t_h, "hohmann", omega_start, omega_target)
    wait_h = wait_time(phi_start, phi_req_h, omega_start, omega_target)
    arr_h = wait_h + t_h
    dv_h = hohmann_delta_v(r1, r2)
    # Bi‑elliptisch Berechnungen
    t_b = bi_time(r1, r2)
    phi_req_b = required_phase(r1, r2, t_b, "bi", omega_start, omega_target)
    wait_b = wait_time(phi_start, phi_req_b, omega_start, omega_target)
    arr_b = wait_b + t_b
    dv_b = bi_delta_v(r1, r2)
    # Schneller Transfer bestimmen
    if arr_h < arr_b:
        fast_name = "Hohmann‑Transferorbit"
        fast_wait = wait_h
        fast_flight = t_h
    else:
        fast_name = "bi‑elliptischer Transferorbit"
        fast_wait = wait_b
        fast_flight = t_b
    # Energieeffizientester Transfer
    if dv_h < dv_b:
        eff_name = "Hohmann‑Transferorbit"
        eff_dv = dv_h
        eff_type = "hohmann"
        eff_phi = phi_req_h
    else:
        eff_name = "bi‑elliptischer Transferorbit"
        eff_dv = dv_b
        eff_type = "bi"
        eff_phi = phi_req_b
    # Ankunftswinkel berechnen
    phi_arr_h = relative_angle_after_time(phi_start, omega_start, omega_target, arr_h)
    # Rückflug vorbereiten (Target zu Start)
    omega_start_ret = omega_target
    omega_target_ret = omega_start
    # Hohmann Rückflug
    t_h_ret = hohmann_time(r1, r2)
    phi_req_h_ret = required_phase(r2, r1, t_h_ret, "hohmann", omega_start_ret, omega_target_ret)
    wait_h_ret = wait_time((-phi_arr_h) % 360, phi_req_h_ret, omega_start_ret, omega_target_ret)
    # Bi‑Rückflug
    t_b_ret = bi_time(r1, r2)
    phi_req_b_ret = required_phase(r2, r1, t_b_ret, "bi", omega_start_ret, omega_target_ret)
    wait_b_ret = wait_time((-phi_arr_h) % 360, phi_req_b_ret, omega_start_ret, omega_target_ret)
    if wait_h_ret < wait_b_ret:
        ret_name = "Hohmann‑Transferorbit"
        ret_wait = wait_h_ret
    else:
        ret_name = "bi‑elliptischer Transferorbit"
        ret_wait = wait_b_ret
    # Zweiter Flug nach Landung (Erde zu Mars) – neuer Startwinkel ist phi_arr_h
    wait_h_new = wait_time(phi_arr_h, phi_req_h, omega_start, omega_target)
    wait_b_new = wait_time(phi_arr_h, phi_req_b, omega_start, omega_target)
    if wait_h_new < wait_b_new:
        next_name = "Hohmann‑Transferorbit"
        next_wait = wait_h_new
    else:
        next_name = "bi‑elliptischer Transferorbit"
        next_wait = wait_b_new
    # Ergebnisse ausgeben
    print()
    print(f"Für eine Reise von {start_p.name} zum {target_p.name} mit einem Startwinkel von {phi_start:.2f}° ist der {fast_name} die schnellste Variante.")
    print(f"Mit ihm benötigt man eine Wartezeit von {fast_wait:.4f} Jahren und eine Reisezeit von weiteren {fast_flight:.4f} Jahren.")
    print(f"Nach {ret_wait:.4f} Jahren könnte das Raumschiff mit dem {ret_name} zurückfliegen.")
    print(f"{next_wait:.4f} Jahre nach der Ankunft auf dem {target_p.name} könnte ein zweites Raumschiff mit dem {next_name} losfliegen.")
    print(f"Der energieeffizienteste Weg ist der {eff_name}. Er benötigt ein Delta v von {eff_dv:.6f} AE/Jahr.")
    # Orbit des effizienten Transfers zeichnen
    fig1, ax1 = draw_orbit(start_p, target_p, phi_start, eff_phi, eff_type)
    plt.show()
    # Energiekostenplot
    fig2, ax2 = plot_energy_costs(planets)
    plt.show()


if __name__ == "__main__":
    main()
