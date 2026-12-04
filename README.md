# 🏛️ Proyecto Integral Agente IA — Secretaría Académica Andes Digital (EP2 + EP3)

Este repositorio contiene la evolución completa del **Agente Inteligente de Secretaría Académica de Andes Digital** (`ISY1010 - Ingeniería de Soluciones con IA`), integrando tanto el núcleo funcional de la **Evaluación Parcial N°2 (EP2)** como la capa completa de **Observabilidad, Telemetría, Seguridad Responsable, Dashboard e Informe Técnico de la Evaluación Parcial N°3 (EP3)**.

---

## 📁 Estructura del Paquete

```text
Proyecto_Andes_Digital_Completo_EP2_EP3/
├── Proyecto_EP2.ipynb                       # Notebook original EP2 (Agente ReAct, Memoria Dual y LangSmith)
├── Proyecto_EP3.ipynb                       # Notebook EP3 (Telemetría, Guardrails PII/Injection, Benchmark y LangSmith)
├── dashboard_observabilidad.py              # Dashboard interactivo de monitoreo en tiempo real (Streamlit + Plotly)
├── Informe_Tecnico_EP3_Andes_Digital.docx   # Informe técnico formal EP3 (5 páginas, APA, tablas listas para completar)
├── memoria_estudiantes.json                 # Memoria persistente de largo plazo de estudiantes
├── registro_tramites.json                   # Base transaccional de tickets generados
├── requirements.txt                         # Dependencias exactas del proyecto
├── .env.example                             # Plantilla de variables de entorno
├── .gitignore                               # Exclusión de credenciales (.env) y caché local
└── README.md                                # Documentación de arquitectura e instalación
```

---

## 📐 Arquitectura de Observabilidad y Seguridad (`IL3.1` – `IL3.4`)

```mermaid
flowchart TD
    U([Estudiante / Usuario]) --> G_IN{Guardrails de Entrada<br/>PII Redaction & Anti-Injection}
    G_IN -->|Bloqueo Seguridad| LOG[(logs_observabilidad_ep3.jsonl)]
    G_IN -->|Consulta Sanitizada| A[AgenteObservadoAndes]
    A --> LP[(Memoria Largo Plazo<br/>memoria_estudiantes.json)]
    A --> CP[(Memoria Corto Plazo<br/>MemorySaver)]
    A --> G{Grafo ReAct LangGraph<br/>Groq: openai/gpt-oss-120b}

    G --> CB[ObservabilidadCallback<br/>Latencia · Tokens · Herramientas]
    CB --> LOG
    G --> LS[[Trazas y Evaluación<br/>LangSmith]]

    G --> T1[consultar_normativa_academica] --> VDB[(FAISS Persistente en Disco)]
    G --> T2[consultar_historial_estudiante] --> LP
    G --> T3[evaluar_requisitos_academicos]
    G --> T4[registrar_solicitud_o_ticket] --> DB[(registro_tramites.json)]

    LOG --> DASH[[Dashboard Monitoreo<br/>Streamlit + Plotly]]
```

---

## 🚀 Guía de Ejecución Rápida

1. **Crear entorno virtual e instalar dependencias:**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. **Configurar credenciales:**
   Renombra `.env.example` a `.env` y asegúrate de tener tus claves activas de `LLM_API_KEY` (Groq), `MISTRAL_EMBED_KEY` (Mistral) y `LANGCHAIN_API_KEY` (LangSmith).
3. **Ejecutar el Notebook EP3 (`Proyecto_EP3.ipynb`):**
   Abre `Proyecto_EP3.ipynb` en VS Code o Jupyter y ejecuta todas las celdas (`Run All`). Esto generará `logs_observabilidad_ep3.jsonl` con las métricas reales de los 8 escenarios y sincronizará el dataset en LangSmith.
4. **Levantar el Dashboard de Observabilidad:**
   ```powershell
   streamlit run dashboard_observabilidad.py
   ```
5. **Finalizar el Informe Técnico (`Informe_Tecnico_EP3_Andes_Digital.docx`):**
   Completa los valores exactos de latencia y tokens obtenidos en la celda 5 dentro de la tabla de resultados del informe y adjunta tus capturas del Dashboard y LangSmith.
