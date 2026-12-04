import os
import json
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Observabilidad Agente IA — Andes Digital (EP3)",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Dashboard de Observabilidad y Telemetría — Agente Secretaría Académica")
st.caption("Evaluación Parcial N°3 (ISY1010) | Monitoreo de Precisión, Latencia, Tokens, Herramientas y Guardrails de Seguridad")

LOGS_FILE = "logs_observabilidad_ep3.jsonl"

def cargar_logs():
    if not os.path.exists(LOGS_FILE):
        return pd.DataFrame()
    registros = []
    with open(LOGS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                registros.append(json.loads(line))
    return pd.DataFrame(registros)

df = cargar_logs()

if df.empty:
    st.warning("⚠️ Aún no existen registros en `logs_observabilidad_ep3.jsonl`. Ejecuta primero `Proyecto_EP3.ipynb` para poblar las métricas.")
    st.stop()

st.sidebar.header("🔎 Filtros de Monitoreo")
escenarios_sel = st.sidebar.multiselect(
    "Escenarios evaluados:",
    options=df["escenario"].unique().tolist(),
    default=df["escenario"].unique().tolist()
)
df_f = df[df["escenario"].isin(escenarios_sel)].copy()

col1, col2, col3, col4, col5 = st.columns(5)
tasa_exito = (1 - df_f["error_detectado"].mean()) * 100
lat_p50 = df_f["latencia_s"].median()
lat_p95 = df_f["latencia_s"].quantile(0.95)
tokens_tot = int(df_f["total_tokens"].sum())
bloqueos_seg = int(df_f["guardrail_bloqueo"].sum())

col1.metric("Tasa Sin Errores", f"{tasa_exito:.1f}%", delta=f"{len(df_f)} trazas")
col2.metric("Latencia Mediana (P50)", f"{lat_p50:.2f} s", delta=f"P95: {lat_p95:.2f} s", delta_color="inverse")
col3.metric("Tokens Consumidos", f"{tokens_tot:,}", delta=f"Prom: {int(df_f['total_tokens'].mean())} tok/req")
col4.metric("Llamadas LLM Totales", int(df_f["llm_calls"].sum()), delta=f"Costo: ${df_f['costo_estimado_usd'].sum():.4f}")
col5.metric("Incidentes Bloqueados", bloqueos_seg, delta="Guardrails Activos")

st.divider()

c_left, c_right = st.columns(2)

with c_left:
    st.subheader("⏱️ Latencia por Escenario y Decisión (segundos)")
    fig_lat = px.bar(
        df_f,
        x="escenario",
        y="latencia_s",
        color="prioridad_resultante",
        text="latencia_s",
        color_discrete_map={
            "NORMAL": "#2563EB",
            "ALTA": "#D97706",
            "CRITICA": "#DC2626",
            "SIN_TICKET": "#059669",
            "BLOQUEADO_SEGURIDAD": "#475569"
        },
        labels={"escenario": "Escenario", "latencia_s": "Latencia (s)", "prioridad_resultante": "Decisión"}
    )
    fig_lat.update_traces(texttemplate="%{text:.2f}s", textposition="outside")
    fig_lat.update_layout(height=370, margin=dict(t=20, b=20))
    st.plotly_chart(fig_lat, use_container_width=True)

with c_right:
    st.subheader("🪙 Uso de Recursos: Tokens de Entrada vs. Salida")
    df_tok = df_f.melt(
        id_vars=["escenario"],
        value_vars=["prompt_tokens", "completion_tokens"],
        var_name="Tipo_Token",
        value_name="Cantidad"
    )
    fig_tok = px.bar(
        df_tok,
        x="escenario",
        y="Cantidad",
        color="Tipo_Token",
        barmode="stack",
        color_discrete_map={"prompt_tokens": "#1E3A8A", "completion_tokens": "#38BDF8"},
        labels={"escenario": "Escenario", "Cantidad": "Tokens"}
    )
    fig_tok.update_layout(height=370, margin=dict(t=20, b=20))
    st.plotly_chart(fig_tok, use_container_width=True)

c_left2, c_right2 = st.columns(2)

with c_left2:
    st.subheader("🛠️ Frecuencia de Invocación de Herramientas (@tool)")
    todas_tools = [t for sublist in df_f["herramientas_usadas"] for t in sublist]
    if todas_tools:
        s_tools = pd.Series(todas_tools).value_counts().reset_index()
        s_tools.columns = ["Herramienta", "Invocaciones"]
        fig_tools = px.bar(
            s_tools, x="Invocaciones", y="Herramienta", orientation="h",
            color="Invocaciones", color_continuous_scale="Blues"
        )
        fig_tools.update_layout(height=320, margin=dict(t=20, b=20), showlegend=False)
        st.plotly_chart(fig_tools, use_container_width=True)
    else:
        st.info("No se invocaron herramientas en los registros filtrados.")

with c_right2:
    st.subheader("🛡️ Auditoría de Seguridad y Privacidad (PII)")
    pii_count = df_f["pii_enmascarados"].apply(lambda x: len(x) > 0).sum()
    seg_summary = pd.DataFrame({
        "Categoría": ["Consultas Limpias", "Con Datos PII Enmascarados", "Bloqueadas por Prompt Injection"],
        "Cantidad": [
            len(df_f) - pii_count - bloqueos_seg,
            pii_count,
            bloqueos_seg
        ]
    })
    fig_pie = px.pie(
        seg_summary, names="Categoría", values="Cantidad", hole=0.45,
        color_discrete_sequence=["#10B981", "#F59E0B", "#EF4444"]
    )
    fig_pie.update_layout(height=320, margin=dict(t=20, b=20))
    st.plotly_chart(fig_pie, use_container_width=True)

st.divider()
st.subheader("📋 Registro Detallado de Trazas y Logs de Ejecución (IE3)")
cols_mostrar = [
    "timestamp", "trace_id", "escenario", "estudiante", "query_sanitizada",
    "prioridad_resultante", "latencia_s", "llm_calls", "total_tokens",
    "pii_enmascarados", "guardrail_bloqueo", "error_detectado"
]
st.dataframe(df_f[cols_mostrar], use_container_width=True)
