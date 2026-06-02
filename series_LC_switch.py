"""
Python version of series_LC_switch.m
====================================
Series  VIN - SW - L - C - GND  circuit with a DC source.
The switch is driven by a control voltage:  Vctrl = 3 V -> ON, 0 V -> OFF,
high on the interval [t1, t2] with
    t1 = 1/(2*flc),   t2 = 1/flc,   flc = 1/(2*pi*sqrt(L*C)).

Model (state x = [iL, Vc]):
    diL/dt = closed(t) * (VIN - Vc) / L
    dVc/dt = iL / C

Run:   python3 series_LC_switch.py
Deps:  numpy, scipy, matplotlib   (pip install numpy scipy matplotlib)
"""
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt

# ---- colors (match the .svg schematic) ----
COL_VIN, COL_VC, COL_IL, COL_CTRL = "#1565C0", "#2ca02c", "#8B0000", "#B8860B"

# ---- parameters ----
VIN = 3.0       # DC source voltage [V]
L   = 1e-3      # inductance  [H]
C   = 1e-6      # capacitance [F]


def resonance(L, C):
    flc = 1.0 / (2 * np.pi * np.sqrt(L * C))
    return flc, 1.0 / flc            # flc, period T


def simulate(VIN=VIN, L=L, C=C, n=6000):
    flc, T = resonance(L, C)
    t1, t2 = 1 / (2 * flc), 1 / flc          # switch ON / OFF instants

    Vctrl  = lambda t: 3.0 if (t1 <= t <= t2) else 0.0
    closed = lambda t: 1.0 if Vctrl(t) > 1.5 else 0.0

    def odefun(t, x):
        iL, Vc = x
        return [closed(t) * (VIN - Vc) / L, iL / C]

    te  = np.linspace(0, 1.5 * T, n)
    sol = solve_ivp(odefun, (0, 1.5 * T), [0.0, 0.0], t_eval=te,
                    rtol=1e-9, atol=1e-12, max_step=T / 4000)
    t, iL, Vc = sol.t, sol.y[0], sol.y[1]
    Vctrl_arr = np.array([Vctrl(x) for x in t])
    return dict(t=t, iL=iL, Vc=Vc, Vctrl=Vctrl_arr,
                Vsrc=np.full_like(t, VIN), flc=flc, T=T, t1=t1, t2=t2)


def make_figure(r):
    tu, m1, m2 = r["t"] * 1e6, r["t1"] * 1e6, r["t2"] * 1e6
    fig, ax = plt.subplots(3, 1, figsize=(8, 6.6))
    fig.patch.set_facecolor("white")

    ax[0].plot(tu, r["Vctrl"], color=COL_CTRL, lw=2)
    ax[0].set_ylabel(r"$V_{ctrl}$ [V]"); ax[0].set_ylim(-0.5, 3.5)
    ax[0].set_title("Switch control voltage  (3 V = ON, 0 V = OFF)", color=COL_CTRL)

    ax[1].plot(tu, r["Vsrc"], color=COL_VIN, lw=2, label=r"$V_{IN}$ (source)")
    ax[1].plot(tu, r["Vc"],   color=COL_VC,  lw=2, label=r"$V_C$ (capacitor)")
    ax[1].axhline(2 * VIN, color="k", ls="--", lw=1)
    ax[1].text(3, 2 * VIN + 0.35, f"peak = 2*VIN = {2*VIN:g} V")
    ax[1].set_ylabel("voltage [V]"); ax[1].set_ylim(-1, 7)
    ax[1].legend(loc="center right")
    ax[1].set_title(r"Source $V_{IN}$ (blue) overlaid with capacitor voltage $V_C$ (green)")

    ax[2].plot(tu, r["iL"] * 1e3, color=COL_IL, lw=2)
    ax[2].axhline(0, color="k", lw=1)
    ax[2].set_xlabel(r"Time [$\mu$s]"); ax[2].set_ylabel(r"$i_L$ [mA]")
    ax[2].set_title(r"Loop current ($i_L=0$ at both switch events: zero-current switching)",
                    color=COL_IL)

    for a in ax:
        a.axvline(m1, color="k", ls=":", lw=1); a.axvline(m2, color="k", ls=":", lw=1)
        a.set_xlim(0, tu.max()); a.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    r = simulate()
    print(f"flc = {r['flc']:.2f} Hz, T = {r['T']*1e6:.2f} us")
    print(f"switch ON {r['t1']*1e6:.2f} us, OFF {r['t2']*1e6:.2f} us")
    print(f"Vc(t2) = {np.interp(r['t2'], r['t'], r['Vc']):.3f} V (theory {2*VIN} V)")
    print(f"iL(t2) = {np.interp(r['t2'], r['t'], r['iL']):.2e} A (theory 0)")
    fig = make_figure(r)
    fig.savefig("Vc_waveform.png", dpi=130)
    print("saved Vc_waveform.png")
    plt.show()
