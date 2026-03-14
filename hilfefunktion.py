"""Hilfefunktion-Modul.
Enthält einfache Berechnungen für Hohmann- und bi-elliptische Transfers.
Die Kommentare sind auf Deutsch, Variablennamen bleiben Englisch (Aufgabenstil).
"""

import math

# Einfache Konstanten für Umrechnungen (AE/Jahr-System)
AU_IN_METERS = 149597900000   # 1 AE in Meter
YEAR_DAYS = 365.256           # Tage pro Jahr
DAY_SECONDS = 86400           # Sekunden pro Tag
YEAR_SECONDS = YEAR_DAYS * DAY_SECONDS
MU_SI = 1.327124e20           # Sonnen-Gravitationsparameter in m^3/s^2

# Gravitationsparameter in AE^3/Jahr^2
MU = MU_SI * (YEAR_SECONDS ** 2) / (AU_IN_METERS ** 3)


def hohmann_time(r1, r2):
    """Berechnet die Flugzeit (Jahre) für einen Hohmann-Transfer zwischen r1 und r2 (AE).
    Nutzt T = sqrt(a^3) im AE/Jahr-System, halbe Ellipse.
    """
    # große Halbachse der Ellipse
    a = (r1 + r2) / 2.0
    # Gesamtumlaufzeit (vereinfachtes Kepler im AE/Jahr-System)
    t_total = math.sqrt(a ** 3)
    # halbe Ellipse
    return 0.5 * t_total


def bi_time(r1, r2):
    """Berechnet die Flugzeit (Jahre) für einen bi-elliptischen Transfer.
    Annahme der Aufgabe: rb = 2 * r2. Zeit = Summe der zwei halben Ellipsen.
    """
    rb = 2.0 * r2
    a1 = (r1 + rb) / 2.0
    a2 = (r2 + rb) / 2.0
    t1 = 0.5 * math.sqrt(a1 ** 3)
    t2 = 0.5 * math.sqrt(a2 ** 3)
    return t1 + t2


def hohmann_delta_v(r1, r2):
    """Berechnet das Δv (AE/Jahr) für einen Hohmann-Transfer (zwei Impulse)."""
    # Kreisbahngeschwindigkeiten
    v1 = math.sqrt(MU / r1)
    v2 = math.sqrt(MU / r2)
    # Transferbahn-Geschwindigkeiten an Perihel (bei r1) und Aphel (bei r2)
    v_p = math.sqrt(MU * (2.0 / r1 - 1.0 / ((r1 + r2) / 2.0)))
    v_a = math.sqrt(MU * (2.0 / r2 - 1.0 / ((r1 + r2) / 2.0)))
    dv1 = abs(v_p - v1)
    dv2 = abs(v2 - v_a)
    return dv1 + dv2


def bi_delta_v(r1, r2):
    """Berechnet das Δv (AE/Jahr) für einen bi-elliptischen Transfer (drei Impulse).
    Annahme: rb = 2 * r2.
    """
    rb = 2.0 * r2

    # Kreisbahn-Geschwindigkeiten
    v_c1 = math.sqrt(MU / r1)
    v_c2 = math.sqrt(MU / r2)

    # 1. Transfer: r1 -> rb
    a1 = (r1 + rb) / 2.0
    v_p1 = math.sqrt(MU * (2.0 / r1 - 1.0 / a1))  # bei r1
    v_a1 = math.sqrt(MU * (2.0 / rb - 1.0 / a1))  # bei rb

    # 2. Transfer: rb -> r2
    a2 = (r2 + rb) / 2.0
    v_a2 = math.sqrt(MU * (2.0 / rb - 1.0 / a2))  # bei rb
    v_p2 = math.sqrt(MU * (2.0 / r2 - 1.0 / a2))  # bei r2

    # Δv an den drei Punkten (Beträge addieren)
    dv1 = abs(v_p1 - v_c1)      # bei r1
    dv2 = abs(v_a2 - v_a1)      # bei rb (Stufenwechsel)
    dv3 = abs(v_c2 - v_p2)      # bei r2
    return dv1 + dv2 + dv3


# pylint: disable=too-many-arguments, too-many-positional-arguments
def required_phase(_r1, _r2, t_flight, orbit_type, _omega_start, omega_target):
    """Bestimmt den benötigten Startwinkel (Grad), damit bei Ankunft ein Treffen erfolgt.
    Für Hohmann: 180° minus Ziel-Winkeländerung. Für bi-elliptisch: 360° minus Ziel-Winkeländerung.
    """
    # Winkeländerung des Zielplaneten während des Flugs
    delta_target = omega_target * t_flight
    if orbit_type == "hohmann":
        phi = 180.0 - delta_target
    else:
        # bi‑elliptisch: zwei halbe Ellipsen -> 360°
        phi = 360.0 - delta_target
    return phi % 360.0


def wait_time(phi_start, phi_target, omega_start, omega_target):
    """Berechnet die Wartezeit (Jahre) vom aktuellen Winkel 
    phi_start bis zum benötigten phi_target."""
    omega_rel = omega_target - omega_start
    diff = (phi_target - phi_start) % 360.0
    if omega_rel == 0:
        return float("inf")
    t = diff / omega_rel
    if t < 0:
        cycle = 360.0 / abs(omega_rel)
        t = t + cycle
    return t


def relative_angle_after_time(phi_initial, omega_start, omega_target, t):
    """Gibt den relativen Winkel (Grad) nach Zeit t (Jahre) zurück."""
    return (phi_initial + (omega_target - omega_start) * t) % 360.0
