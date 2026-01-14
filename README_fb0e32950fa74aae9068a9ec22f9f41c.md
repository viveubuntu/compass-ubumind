
# 🧭 COMPASS™ - Sistema de Diagnóstico UBUMIND

## Instalación y Configuración

### 1. Requisitos del Sistema
- Python 3.8 o superior
- Conexión a internet

### 2. Instalación de Dependencias
```bash
pip install -r requirements.txt
```

### 3. Ejecutar la Aplicación
```bash
streamlit run compass_app.py
```

### 4. Acceso
La aplicación se abrirá automáticamente en tu navegador en:
`http://localhost:8501`

## Características Principales

### 🔍 Encuesta PULSE
- 12 preguntas cuantitativas (escala 1-5)
- 2 preguntas abiertas opcionales
- Interfaz intuitiva y profesional

### 🧠 Análisis Inteligente
- Algoritmo de clasificación automática por cuadrantes
- Ponderación inteligente de respuestas
- Identificación de patrones culturales

### 🧭 Brújula UBUMIND™
- **NORTE**: Lo que debemos cuidar (fortalezas)
- **SUR**: Lo que nos drena (debilidades críticas)
- **ESTE**: Lo que necesitamos instalar (mejoras)
- **OESTE**: Lo que debemos abrir/conversar (diálogo)

### 📊 Visualizaciones
- Gráfico radar cultural
- Barras por cuadrante
- Badges de score con colores intuitivos

### 📄 Reporte Ejecutivo
- Resumen de hallazgos
- Recomendaciones específicas
- Cartas UBUMIND™ sugeridas

## Estructura del Sistema

### Algoritmo de Clasificación
```python
Thresholds:
- Fortaleza (NORTE): ≥ 4.0
- Debilidad (SUR): ≤ 2.5  
- Conversación (OESTE): ≤ 3.0
- Instalación (ESTE): 2.5 - 3.9
```

### Recomendación de Cartas
El sistema recomienda automáticamente cartas UBUMIND™ basadas en:
- Dimensión identificada (ej: Comunicación → Escucha, Diálogo)
- Cuadrante de clasificación
- Nivel de urgencia del problema

## Personalización

### Modificar Preguntas
Edita el diccionario `PULSE_QUESTIONS` en `compass_app.py`

### Ajustar Thresholds
Modifica los valores en `CompassAnalyzer.__init__()`

### Cambiar Cartas Recomendadas
Actualiza el `card_mapping` en el método `generate_brujula()`

## Despliegue en Producción

### Streamlit Cloud (Gratuito)
1. Sube el código a GitHub
2. Conecta tu repositorio en streamlit.io
3. Deploy automático

### Heroku
```bash
# Crear Procfile
echo "web: streamlit run compass_app.py --server.port=$PORT --server.address=0.0.0.0" > Procfile

# Deploy
git add .
git commit -m "Deploy COMPASS app"
git push heroku main
```

## Soporte y Contacto
Para soporte técnico o consultas sobre la metodología UBUMIND™:
- Email: soporte@viveubuntu.com
- Web: www.ubumind.com

---
**COMPASS™ by Vive Ubuntu** - Diagnóstico Cultural Inteligente
