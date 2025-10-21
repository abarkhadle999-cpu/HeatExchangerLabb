# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 14:27:30 2025

@author: abdirahmaan.barkhad
"""
# app.py
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- Streamlit page setup ---
st.set_page_config(page_title="Heat Exchanger NTU Simulation", layout="wide")
st.title("🌡️ Heat Exchanger NTU Simulation")
st.write("Explore **parallel** and **counterflow** heat exchangers using the NTU–Effectiveness method.")

# --- Input controls ---
col1, col2 = st.columns(2)

with col1:
    Th_in = st.number_input("Hot inlet temperature (°C)", 0.0, 500.0, 100.0, step=1.0)
    Tc_in = st.number_input("Cold inlet temperature (°C)", 0.0, 500.0, 25.0, step=1.0)
    U = st.number_input("Overall heat transfer coefficient U (W/m²·K)", 10.0, 5000.0, 500.0, step=10.0)
    A = st.number_input("Heat transfer area A (m²)", 0.1, 100.0, 10.0, step=0.5)

with col2:
    mh = st.number_input("Hot mass flow rate (kg/s)", 0.1, 10.0, 1.0, step=0.1)
    mc = st.number_input("Cold mass flow rate (kg/s)", 0.1, 10.0, 1.0, step=0.1)
    flow_type = st.radio("Flow configuration", ["Parallel", "Counterflow"], horizontal=True)

# --- Constants ---
cph = 4180.0
cpc = 4180.0
Ch = mh * cph
Cc = mc * cpc
Cmin = min(Ch, Cc)
Cmax = max(Ch, Cc)
Cr = Cmin / Cmax
NTU = U * A / Cmin

# --- NTU–Effectiveness formulas ---
if flow_type == "Parallel":
    eps = (1 - np.exp(-NTU * (1 + Cr))) / (1 + Cr)
else:
    if abs(1 - Cr) < 1e-6:
        eps = NTU / (1 + NTU)
    else:
        eps = (1 - np.exp(-NTU * (1 - Cr))) / (1 - Cr * np.exp(-NTU * (1 - Cr)))

# --- Energy and temperatures ---
Q = eps * Cmin * (Th_in - Tc_in)
Th_out = Th_in - Q / Ch
Tc_out = Tc_in + Q / Cc

# --- Plot temperature profiles ---
x = np.linspace(0, 1, 50)
if flow_type == "Parallel":
    Th = np.linspace(Th_in, Th_out, 50)
    Tc = np.linspace(Tc_in, Tc_out, 50)
else:
    Th = np.linspace(Th_in, Th_out, 50)
    Tc = np.linspace(Tc_out, Tc_in, 50)

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(x, Th, 'r-', label="Hot fluid")
ax.plot(x, Tc, 'b-', label="Cold fluid")
ax.set_xlabel("Normalized length")
ax.set_ylabel("Temperature (°C)")
ax.set_title(f"{flow_type} Heat Exchanger")
ax.legend()

# --- Add inlet/outlet labels ---
if flow_type == "Parallel":
    # both fluids flow left → right
    ax.text(0.0, Th[0], "Hot Inlet", color='r', va='bottom', fontsize=9)
    ax.text(1.0, Th[-1], "Hot Outlet", color='r', ha='right', va='bottom', fontsize=9)
    ax.text(0.0, Tc[0], "Cold Inlet", color='b', va='top', fontsize=9)
    ax.text(1.0, Tc[-1], "Cold Outlet", color='b', ha='right', va='top', fontsize=9)

    # arrows showing direction
    ax.annotate("", xy=(0.8, Th[int(len(Th)/2)]), xytext=(0.3, Th[int(len(Th)/2)]),
                arrowprops=dict(arrowstyle="->", color='r', lw=1.5))
    ax.annotate("", xy=(0.8, Tc[int(len(Tc)/2)]), xytext=(0.3, Tc[int(len(Tc)/2)]),
                arrowprops=dict(arrowstyle="->", color='b', lw=1.5))

else:
    # hot left → right, cold right → left
    ax.text(0.0, Th[0], "Hot Inlet", color='r', va='bottom', fontsize=9)
    ax.text(1.0, Th[-1], "Hot Outlet", color='r', ha='right', va='bottom', fontsize=9)
    ax.text(1.0, Tc[0], "Cold Inlet", color='b', ha='right', va='top', fontsize=9)
    ax.text(0.0, Tc[-1], "Cold Outlet", color='b', va='top', fontsize=9)

    # arrows showing direction
    ax.annotate("", xy=(0.8, Th[int(len(Th)/2)]), xytext=(0.3, Th[int(len(Th)/2)]),
                arrowprops=dict(arrowstyle="->", color='r', lw=1.5))
    ax.annotate("", xy=(0.3, Tc[int(len(Tc)/2)]), xytext=(0.8, Tc[int(len(Tc)/2)]),
                arrowprops=dict(arrowstyle="->", color='b', lw=1.5))

st.pyplot(fig)

# --- Results section ---
st.subheader("📊 Simulation Results")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Effectiveness (ε)", f"{eps:.3f}")
col2.metric("Heat Transfer Q", f"{Q/1000:.2f} kW")
col3.metric("Hot Outlet (°C)", f"{Th_out:.2f}")
col4.metric("Cold Outlet (°C)", f"{Tc_out:.2f}")

st.caption("Simulation uses the NTU–Effectiveness method for steady-state heat exchangers.")
