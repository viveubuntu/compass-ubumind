
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json

# Configuración de la página
st.set_page_config(
    page_title="COMPASS™ - Diagnóstico UBUMIND",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #2E8B57;
        margin-bottom: 2rem;
    }
    .cuadrante-card {
        border: 2px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f9f9f9;
    }
    .score-badge {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-weight: bold;
        color: white;
    }
    .score-high { background-color: #28a745; }
    .score-medium { background-color: #ffc107; color: black; }
    .score-low { background-color: #dc3545; }
</style>
""", unsafe_allow_html=True)

# Definiciones (copiadas del sistema principal)
PULSE_QUESTIONS = {
    "confianza_comunicar": {
        "id": 1,
        "dimension": "Seguridad Psicológica",
        "pregunta": "Puedo expresar mis ideas y preocupaciones sin temor a consecuencias negativas",
        "cuadrante_principal": "OESTE",
        "peso": 1.2
    },
    "seguridad_ayuda": {
        "id": 2,
        "dimension": "Apoyo Mutuo",
        "pregunta": "Me siento cómodo pidiendo apoyo cuando lo necesito",
        "cuadrante_principal": "NORTE",
        "peso": 1.0
    },
    "claridad_expectativas": {
        "id": 3,
        "dimension": "Estructura",
        "pregunta": "Tengo claridad sobre mis responsabilidades y lo que se espera de mí",
        "cuadrante_principal": "ESTE",
        "peso": 1.1
    },
    "coordinacion": {
        "id": 4,
        "dimension": "Colaboración",
        "pregunta": "Cumplimos los acuerdos que hacemos como equipo",
        "cuadrante_principal": "ESTE",
        "peso": 1.2
    },
    "espacios_conversacion": {
        "id": 5,
        "dimension": "Comunicación",
        "pregunta": "Tenemos espacios reales para conversar sobre lo que nos preocupa",
        "cuadrante_principal": "OESTE",
        "peso": 1.1
    },
    "reconocimiento": {
        "id": 6,
        "dimension": "Valoración",
        "pregunta": "Mi contribución es vista y valorada por el equipo",
        "cuadrante_principal": "NORTE",
        "peso": 1.0
    },
    "trato_presion": {
        "id": 7,
        "dimension": "Resiliencia",
        "pregunta": "Mantenemos el respeto mutuo incluso en momentos de alta presión",
        "cuadrante_principal": "SUR",
        "peso": 1.1
    },
    "manejo_conflictos": {
        "id": 8,
        "dimension": "Resolución",
        "pregunta": "Cuando hay desacuerdos, los abordamos constructivamente",
        "cuadrante_principal": "OESTE",
        "peso": 1.2
    },
    "pertenencia": {
        "id": 9,
        "dimension": "Conexión",
        "pregunta": "Siento que mi presencia importa en este equipo",
        "cuadrante_principal": "NORTE",
        "peso": 1.0
    },
    "energia_equipo": {
        "id": 10,
        "dimension": "Vitalidad",
        "pregunta": "El equipo me da más energía de la que me quita",
        "cuadrante_principal": "SUR",
        "peso": 1.3
    },
    "justicia": {
        "id": 11,
        "dimension": "Equidad",
        "pregunta": "Las decisiones se toman de manera justa y transparente",
        "cuadrante_principal": "OESTE",
        "peso": 1.1
    },
    "intencion_permanencia": {
        "id": 12,
        "dimension": "Compromiso",
        "pregunta": "Veo mi futuro profesional en esta organización",
        "cuadrante_principal": "NORTE",
        "peso": 1.0
    }
}

class CompassAnalyzer:
    def __init__(self):
        self.pulse_questions = PULSE_QUESTIONS
        self.thresholds = {
            "fortaleza": 4.0,
            "debilidad": 2.5,
            "oportunidad": 3.5,
            "conversacion": 3.0
        }

    def analyze_pulse_data(self, responses_df):
        results = {
            "NORTE": {"items": [], "score": 0, "descripcion": "Lo que debemos CUIDAR"},
            "SUR": {"items": [], "score": 0, "descripcion": "Lo que nos DRENA"}, 
            "ESTE": {"items": [], "score": 0, "descripcion": "Lo que necesitamos INSTALAR"},
            "OESTE": {"items": [], "score": 0, "descripcion": "Lo que debemos ABRIR/CONVERSAR"}
        }

        for question_key, question_data in self.pulse_questions.items():
            if question_key in responses_df.columns:
                avg_score = responses_df[question_key].mean()
                weighted_score = avg_score * question_data["peso"]

                item_analysis = {
                    "pregunta": question_data["pregunta"],
                    "dimension": question_data["dimension"],
                    "score": round(avg_score, 2),
                    "weighted_score": round(weighted_score, 2),
                    "n_responses": len(responses_df[question_key].dropna()),
                    "std": round(responses_df[question_key].std(), 2)
                }

                cuadrante = self._classify_item(avg_score, question_data)
                results[cuadrante]["items"].append(item_analysis)

        for cuadrante in results:
            if results[cuadrante]["items"]:
                scores = [item["weighted_score"] for item in results[cuadrante]["items"]]
                results[cuadrante]["score"] = round(np.mean(scores), 2)

        return results

    def _classify_item(self, score, question_data):
        cuadrante_base = question_data["cuadrante_principal"]

        if score >= self.thresholds["fortaleza"]:
            return "NORTE"
        elif score <= self.thresholds["debilidad"]:
            return "SUR"
        elif cuadrante_base == "OESTE" and score <= self.thresholds["conversacion"]:
            return "OESTE"
        else:
            return "ESTE"

    def generate_brujula(self, pulse_results):
        brujula = {
            "timestamp": datetime.now().isoformat(),
            "cuadrantes": {},
            "cartas_recomendadas": {}
        }

        card_mapping = {
            "NORTE": {
                "Apoyo Mutuo": ["Interdependencia", "Apoyo Mutuo", "Confianza"],
                "Valoración": ["Reconocimiento", "Celebración", "Aprecio"],
                "Conexión": ["Pertenencia", "Comunidad", "Inclusión"],
                "Compromiso": ["Propósito", "Legado", "Visión Compartida"]
            },
            "SUR": {
                "Resiliencia": ["Resiliencia", "Adaptabilidad", "Fortaleza Interior"],
                "Vitalidad": ["Regeneración", "Cuidado", "Sostenibilidad"],
                "default": ["Dejar Ir", "Transformación", "Equilibrio"]
            },
            "ESTE": {
                "Estructura": ["Claridad de Roles", "Acuerdos de Equipo", "Alineación"],
                "Colaboración": ["Sinergia", "Co-creación", "Inteligencia Colectiva"],
                "default": ["Rituales de Colaboración", "Feedback Constructivo", "Diseño"]
            },
            "OESTE": {
                "Seguridad Psicológica": ["Apertura", "Vulnerabilidad", "Espacio Seguro"],
                "Comunicación": ["Escucha", "Diálogo Generativo", "Presencia"],
                "Resolución": ["Manejo de Conflictos", "Diálogo Compasivo", "Reparación"],
                "default": ["Comunicación Fluida", "Transparencia", "Conversación"]
            }
        }

        for cuadrante, data in pulse_results.items():
            items_ordenados = sorted(data["items"], 
                                   key=lambda x: x["weighted_score"], 
                                   reverse=(cuadrante == "NORTE"))

            top_items = items_ordenados[:2]

            brujula["cuadrantes"][cuadrante] = {
                "titulo": data["descripcion"],
                "score_general": data["score"],
                "items_principales": top_items,
                "recomendacion": self._generate_recommendation(cuadrante, top_items)
            }

            # Recomendar cartas
            recommended = []
            for item in top_items:
                dimension = item["dimension"]
                if dimension in card_mapping[cuadrante]:
                    recommended.extend(card_mapping[cuadrante][dimension][:2])
                else:
                    recommended.extend(card_mapping[cuadrante]["default"][:2])

            brujula["cartas_recomendadas"][cuadrante] = list(set(recommended))[:3]

        return brujula

    def _generate_recommendation(self, cuadrante, items):
        if cuadrante == "NORTE":
            return "Ritualizar y proteger estas fortalezas con prácticas semanales"
        elif cuadrante == "SUR":
            return "Intervención directa urgente en estas áreas de desgaste"
        elif cuadrante == "ESTE":
            return "Diseñar e instalar nuevas prácticas sistemáticas"
        else:
            return "Facilitar conversaciones estructuradas sobre estos temas"

# Función principal de la app
def main():
    st.markdown('<h1 class="main-header">🧭 COMPASS™ - Diagnóstico UBUMIND</h1>', unsafe_allow_html=True)

    # Sidebar para navegación
    st.sidebar.title("Navegación")
    page = st.sidebar.selectbox("Selecciona una página:", 
                               ["Encuesta PULSE", "Análisis y Brújula", "Reporte Ejecutivo"])

    if page == "Encuesta PULSE":
        show_pulse_survey()
    elif page == "Análisis y Brújula":
        show_analysis()
    else:
        show_executive_report()

def show_pulse_survey():
    st.header("📋 Encuesta PULSE - Diagnóstico Cultural")

    st.markdown("""
    **Instrucciones:** Responde cada pregunta según tu experiencia en el equipo.
    Usa la escala de 1 (Nunca) a 5 (Siempre).
    """)

    # Formulario de encuesta
    with st.form("pulse_survey"):
        responses = {}

        st.subheader("Preguntas de Evaluación")

        for i, (key, question_data) in enumerate(PULSE_QUESTIONS.items(), 1):
            st.markdown(f"**{i}. {question_data['pregunta']}**")
            responses[key] = st.select_slider(
                f"Pregunta {i}",
                options=[1, 2, 3, 4, 5],
                value=3,
                format_func=lambda x: {1: "Nunca", 2: "Raramente", 3: "A veces", 4: "Frecuentemente", 5: "Siempre"}[x],
                key=f"q_{key}"
            )
            st.markdown("---")

        st.subheader("Preguntas Abiertas (Opcional)")

        desconecta = st.text_area("Una cosa que hoy nos está desconectando como equipo es...")
        cuidar = st.text_area("Una cosa que necesitamos cuidar más es...")

        submitted = st.form_submit_button("Enviar Respuestas", type="primary")

        if submitted:
            # Guardar respuestas en session_state
            st.session_state.responses = responses
            st.session_state.open_responses = {
                "desconecta": desconecta,
                "cuidar": cuidar
            }
            st.success("✅ Respuestas guardadas correctamente!")
            st.info("Ve a la página 'Análisis y Brújula' para ver los resultados.")

def show_analysis():
    st.header("🧠 Análisis Inteligente y Brújula UBUMIND™")

    if 'responses' not in st.session_state:
        st.warning("⚠️ Primero completa la encuesta PULSE.")
        return

    # Crear DataFrame con las respuestas
    responses_df = pd.DataFrame([st.session_state.responses])

    # Analizar datos
    analyzer = CompassAnalyzer()
    pulse_results = analyzer.analyze_pulse_data(responses_df)
    brujula = analyzer.generate_brujula(pulse_results)

    # Mostrar brújula
    st.subheader("🧭 Tu Brújula UBUMIND™")

    # Crear 4 columnas para los cuadrantes
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)

    cuadrantes_cols = {
        "NORTE": col1,
        "ESTE": col2,
        "OESTE": col3,
        "SUR": col4
    }

    colors = {
        'NORTE': '#2E8B57',
        'SUR': '#DC143C',
        'ESTE': '#4169E1',
        'OESTE': '#FF8C00'
    }

    for cuadrante, col in cuadrantes_cols.items():
        data = brujula["cuadrantes"][cuadrante]

        with col:
            # Determinar color del badge según score
            score = data["score_general"]
            if score >= 4.0:
                badge_class = "score-high"
            elif score >= 3.0:
                badge_class = "score-medium"
            else:
                badge_class = "score-low"

            st.markdown(f"""
            <div class="cuadrante-card" style="border-color: {colors[cuadrante]};">
                <h3 style="color: {colors[cuadrante]};">{cuadrante}</h3>
                <p><strong>{data['titulo']}</strong></p>
                <span class="score-badge {badge_class}">Score: {score:.1f}/5.0</span>
                <p><em>{data['recomendacion']}</em></p>
                <p><strong>Cartas Recomendadas:</strong><br>
                {', '.join(brujula['cartas_recomendadas'][cuadrante])}</p>
            </div>
            """, unsafe_allow_html=True)

    # Gráfico radar
    st.subheader("📊 Vista Radar de tu Cultura")

    categories = list(brujula["cuadrantes"].keys())
    values = [brujula["cuadrantes"][cat]["score_general"] for cat in categories]

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Score Cultural',
        line_color='rgb(46, 139, 87)'
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 5]
            )),
        showlegend=True,
        title="Radar Cultural - Brújula UBUMIND™"
    )

    st.plotly_chart(fig, use_container_width=True)

def show_executive_report():
    st.header("📄 Reporte Ejecutivo")

    if 'responses' not in st.session_state:
        st.warning("⚠️ Primero completa la encuesta PULSE.")
        return

    st.markdown("""
    ## Resumen Ejecutivo - Diagnóstico Cultural COMPASS™

    **Fecha del Análisis:** {fecha}

    ### Hallazgos Principales

    Este reporte presenta los resultados del diagnóstico cultural COMPASS™ basado en la metodología UBUMIND™.
    El análisis identifica cuatro áreas clave para el desarrollo cultural:

    """.format(fecha=datetime.now().strftime("%d/%m/%Y")))

    # Recrear análisis
    responses_df = pd.DataFrame([st.session_state.responses])
    analyzer = CompassAnalyzer()
    pulse_results = analyzer.analyze_pulse_data(responses_df)
    brujula = analyzer.generate_brujula(pulse_results)

    # Mostrar recomendaciones por cuadrante
    for cuadrante, data in brujula["cuadrantes"].items():
        st.markdown(f"""
        ### {cuadrante} - {data['titulo']}
        **Score General:** {data['score_general']:.1f}/5.0

        **Recomendación:** {data['recomendacion']}

        **Cartas UBUMIND™ Sugeridas:** {', '.join(brujula['cartas_recomendadas'][cuadrante])}

        ---
        """)

    # Botón de descarga
    if st.button("📥 Descargar Reporte Completo"):
        st.success("Funcionalidad de descarga disponible en la versión completa.")

if __name__ == "__main__":
    main()
