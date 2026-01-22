
import numpy as np
import pandas as pd
import streamlit as st
from scipy.integrate import solve_ivp
import plotly.graph_objects as go

st.set_page_config(page_title="Model SI: S(t), I(t)", layout="wide")

st.title("Model SI (z usuwaniem): układ równań dla S(t) i I(t)")
st.latex(r"S'(t) = -\beta \frac{S(t) I(t)}{N}")
st.latex(r"I'(t) = \beta \frac{S(t) I(t)}{N} - \gamma I(t)")

with st.expander("Opis", expanded=False):
    st.markdown(
        """
Aplikacja pozwala badać trajektorie **S(t)** oraz **I(t)** w czasie dla zmiennych parametrów
\(\beta, \gamma, N\) oraz warunków początkowych \(S(0), I(0)\).

- \(S(t)\) – liczba podatnych  
- \(I(t)\) – liczba zakażonych  
- \(N\) – (stała) liczebność populacji używana w członie kontaktów  
- \(\beta\) – współczynnik transmisji  
- \(\gamma\) – tempo „usuwania” z klasy I (np. wyzdrowienie/izolacja)
        """
    )

# --- Panel boczny ---
st.sidebar.header("Parametry modelu")

N = st.sidebar.number_input("N (populacja w mianowniku)", min_value=1.0, value=1000.0, step=10.0, format="%.0f")

beta = st.sidebar.slider("β (transmisja)", min_value=0.0, max_value=2.0, value=0.35, step=0.01)
gamma = st.sidebar.slider("γ (usuwanie z I)", min_value=0.0, max_value=2.0, value=0.20, step=0.01)

st.sidebar.subheader("Warunki początkowe")
S0 = st.sidebar.number_input("S(0)", min_value=0.0, value=float(N-1), step=1.0, format="%.0f")
I0 = st.sidebar.number_input("I(0)", min_value=0.0, value=1.0, step=1.0, format="%.0f")

st.sidebar.subheader("Horyzont i siatka czasu")
t_max = st.sidebar.slider("t_max", min_value=1.0, max_value=365.0, value=120.0, step=1.0)
n_points = st.sidebar.slider("Liczba punktów wykresu", min_value=100, max_value=5000, value=800, step=50)

st.sidebar.subheader("Ustawienia numeryczne")
rtol = st.sidebar.select_slider("rtol", options=[1e-3, 1e-5, 1e-7, 1e-9], value=1e-7)
atol = st.sidebar.select_slider("atol", options=[1e-6, 1e-8, 1e-10, 1e-12], value=1e-10)

# --- Walidacja ---
if S0 + I0 > N:
    st.warning("Uwaga: S(0) + I(0) > N. Model nadal policzy trajektorie, ale interpretacja jako podział populacji może być niespójna.")

# --- Model ---
def rhs(t, y, beta, gamma, N):
    S, I = y
    dS = -beta * S * I / N
    dI =  beta * S * I / N - gamma * I
    return [dS, dI]

t_eval = np.linspace(0.0, t_max, int(n_points))

sol = solve_ivp(
    fun=lambda t, y: rhs(t, y, beta, gamma, N),
    t_span=(0.0, t_max),
    y0=[S0, I0],
    t_eval=t_eval,
    method="RK45",
    rtol=rtol,
    atol=atol
)

if not sol.success:
    st.error("Nie udało się rozwiązać układu ODE: " + str(sol.message))
    st.stop()

S = sol.y[0]
I = sol.y[1]
t = sol.t

# --- Wykresy ---
col1, col2 = st.columns([2, 1], gap="large")

with col1:
    st.subheader("Trajektorie w czasie")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=S, mode="lines", name="S(t)"))
    fig.add_trace(go.Scatter(x=t, y=I, mode="lines", name="I(t)"))

    fig.update_layout(
        xaxis_title="t",
        yaxis_title="liczebność",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Portret fazowy: I względem S")
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=S, y=I, mode="lines", name="trajektoria (S,I)"))
    fig2.update_layout(
        xaxis_title="S",
        yaxis_title="I",
        hovermode="closest",
        showlegend=False
    )
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    st.subheader("Podsumowanie")

    R0 = np.nan
    if gamma > 0:
        R0 = beta / gamma

    st.metric("R₀ = β / γ", value=("∞" if gamma == 0 else f"{R0:.3f}"))

    df = pd.DataFrame({"t": t, "S": S, "I": I})
    st.dataframe(df.head(15), use_container_width=True, height=320)

    st.download_button(
        label="Pobierz wyniki (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="si_results.csv",
        mime="text/csv"
    )

    st.caption("Wskazówka: możesz zmieniać parametry w panelu bocznym; wykresy aktualizują się automatycznie.")

st.divider()

st.subheader("Interpretacja i kontrola jakości")
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("**Monotoniczność S(t)**")
    st.write("min dS/dt:", float(np.min(-beta * S * I / N)))
    st.write("Czy S(t) jest niemalejące? (powinno maleć lub stać):", bool(np.all(np.diff(S) <= 1e-8)))

with c2:
    st.markdown("**Nieujemność**")
    st.write("min S:", float(np.min(S)))
    st.write("min I:", float(np.min(I)))

with c3:
    st.markdown("**Spójność (S+I)**")
    st.write("S(0)+I(0):", float(S[0] + I[0]))
    st.write("S(t)+I(t) na końcu:", float(S[-1] + I[-1]))
    st.write("Uwaga: przy γ>0 suma S+I zwykle maleje (bo część odpływa z I).")
