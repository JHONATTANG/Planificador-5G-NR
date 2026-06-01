# 📡 Proyecto Final: Planificación de una Red 5G con Xirio y Python (Streamlit)

---

## 🎓 Información Académica y Autoría

*   **Asignatura:** Comunicaciones Móviles
*   **Programa:** Ingeniería en Telecomunicaciones
*   **Facultad:** Facultad Tecnológica
*   **Institución:** Universidad Distrital Francisco José de Caldas — Bogotá D.C., Colombia
*   **Fecha de Presentación:** 02 de junio de 2026

### 👥 Integrantes y Códigos:
*   **Jhonattan González** — Cod. `20232373034`
*   **Michael Daniel Coy Barrera** — Cod. `20232373015`
*   **Diego Armando Olave Olave** — Cod. `20242373010`

---

## 📝 Resumen del Proyecto

Este repositorio contiene el código fuente, la documentación técnica y el modelado físico de la versión consolidada del **Sistema de Simulación, Planificación y Análisis Técnico de Redes 5G NR mmWave** georreferenciado específicamente para la geografía y condiciones climáticas de la ciudad de **Pasto, Nariño, Colombia**.

La herramienta ha sido desarrollada en **Python** utilizando el framework interactivo **Streamlit** para la interfaz de usuario, y está diseñada para integrarse como un pre-procesador de balance de enlace y visualización avanzada complementario a la planificación electromagnética en la plataforma profesional de simulación de coberturas **Xirio**.

El software calcula con precisión el **Presupuesto de Enlace (Link Budget)** de subida y bajada, evalúa la cobertura mediante el **modelo de propagación UIT-R P.1411**, estima la capacidad de transmisión del canal y genera grids hexagonales de estaciones base con **sectorización de 180° (Norte/Sur)**. Además, ofrece un completo panel de modelado físico 3D e instrumentación de radiofrecuencia (RF) avanzada en tiempo real con **Apache ECharts-GL** e importaciones directas para **Xirio**.

---

## 🚀 Arquitectura y Organización del Simulador

El aplicativo web se organiza en **5 pestañas temáticas especializadas** que abordan desde los fundamentos de propagación teórica hasta la validación física 3D en laboratorios virtuales:

### 📑 Tab 1: Balance de Enlace y Referencia UIT-R P.1411
*   **Panel de Presupuesto de Enlace (Link Budget)**: Computa las potencias transmitidas (DL gNodeB / UL UE), las pérdidas por alimentadores, la ganancia de las antenas, la atenuación pluvial por clima andino (**UIT-R P.838**) y las pérdidas de penetración en edificios ($20$ dB).
*   **Sensibilidad RSRP**: Calcula la sensibilidad del receptor sobre el ancho de banda del elemento de recurso (SCS de 120 kHz para numerología 3) de forma estricta según las especificaciones de la **3GPP**.
*   **Radios de Cobertura ($Rc$)**: Determina el radio máximo útil LoS (con Línea de Vista) y NLoS (sin Línea de Vista) para establecer la separación óptima entre estaciones base.
*   **Métricas Premium**: Encabezado estilizado con gradientes HSL y efectos glassmorphism que sintetiza el total de celdas requeridas, separación de antenas en metros, extensión del área geográfica de Pasto simulada en km² y el radio de cobertura solved.

### 📑 Tab 2: Planificador Geográfico e Interactividad Leaflet (HD)
*   **Mapeo de Alta Velocidad (Canvas Renderer)**: Utiliza un Canvas Renderer personalizado en Javascript (`L.canvas()`) que permite dibujar e interactuar con más de 1,300 celdas sectorizadas y polígonos electromagnéticos en **menos de 40 milisegundos**, sin lag del navegador.
*   **Sectorización Co-canal Real de 180°**: Dibuja cada estación gNodeB como dos sectores contrapuestos (Norte a 0° en verde cian y Sur a 180° en azul cobalto), simulando los lóbulos poligonales y evaluando los solapamientos de interferencia co-canal ($C/I$).
*   **Capas Premium Seleccionables**: Conmutación de mapas base en tiempo real:
    - *OpenStreetMap Estándar*: Callejero detallado de Pasto con todos los nombres de avenidas, calles y puntos de referencia.
    - *ESRI World Imagery*: Capa satelital real de alta resolución para visualizar tejados y texturas de terreno.
    - *ESRI World Street Map*: Callejero cartográfico ideal para ingeniería.
    - *OpenTopoMap*: Capa topográfica con curvas de nivel e información de altura.
    - *CartoDB Voyager*: Estilo callejero moderno y minimalista.
*   **Caja de Herramientas GIS Integrada**: Habilita herramientas profesionales de interacción espacial:
    - *Native Fullscreen*: Botón para expandir el mapa geográfico a pantalla completa nativa del navegador.
    - *Geocoder*: Buscador de direcciones y lugares emblemáticos de Pasto (ej: "Plaza de Nariño") con centrado instantáneo.
    - *Measure Tool*: Regla interactiva para trazar trayectos poligonales y áreas, midiendo distancias y superficies en tiempo real.
    - *Locate GPS*: Sistema para geolocalizar al usuario mediante GPS del dispositivo.
    - *Escala Métrica*: Regla gráfica en la esquina inferior izquierda del mapa.

### 📑 Tab 3: Análisis Multiescenario (MIMO vs SISO)
*   **Comparación de Numerologías**: Evalúa dinámicamente el comportamiento físico de las Numerologías 1 (30 kHz), 2 (60 kHz) y 3 (120 kHz) en la banda de ondas milimétricas.
*   **MIMO vs SISO**: Compara escenarios con MIMO Activo (DL 64x4, UL 2x4 con ganancia de multiplexación de 2.2 dB) contra antenas SISO simples.
*   **Métricas de Desempeño**: Reporta velocidades de descarga pico (Throughput DL en Gbps), subida (Throughput UL en Mbps), número de Resource Blocks (RBs) y la temporización exacta de slots y símbolos OFDM.

### 📑 Tab 4: Visualización 3D e Instrumentación RF
*   **Estructura gNodeB y Arreglo MIMO 3D**: Dibuja en 3D el mástil monopolo gris metalizado escalado a la altura configurable del sidebar, la base de concreto, los chasis de las antenas sectoriales, y los parches radiantes dinámicos (matriz 8x8 de parches cian/amarillos con MIMO Activo y dipolo único verde con SISO).
*   **Relieve Topográfico 3D de Pasto**:
    - *Malla de Relieve Sólida (bar3D)*: Bloque topográfico continuo de alta definición ($20\times 20 = 400$ columnas 3D) en los límites geográficos exactos de Pasto, donde el tamaño `"barSize": 4.3` fusiona los bloques de bar3D en una superficie sólida y continua.
    - *Fórmula Fractal Realista*: Mapea matemáticamente el declive inclinado del Valle de Atriz (2,527 m.s.n.m.), el Volcán Galeras al oeste (4,276 m.s.n.m.) incorporando una depresión cóncava de caldera/cráter en su cumbre, y las cordilleras rugosas andinas de 4 octavas.
    - *Estabilidad WebGL*: Las coordenadas de la malla se normalizan linealmente en Python a un rango seguro de `[-50.0, 50.0]` y se simplificó el modelo de iluminación para omitir el cálculo pesado de sombras en shaders de profundidad. Esto reduce el peso del payload HTML a solo **12KB** y elimina por completo los bloqueos o congelamientos de tarjeta gráfica, cargando de forma fluida en cualquier navegador.
*   **Consola Científica e Instrumentación RF de 3 Columnas**:
    - *Analizador de Espectro*: Grafica la potencia espectral de canal ($\text{dBm/RE}$) en frecuencia absoluta de GHz centrada en la portadora $f_c$ ($\pm 250\text{ MHz}$). Muestra la banda activa útil ($B_{active} = 380.16\text{ MHz}$) sombreada, las líneas límite del canal y el fading selectivo por multitrayecto (MIMO Stream 0/1).
    - *Osciloscopio RF*: Traza la portadora senoidal modulada en voltaje ($V$) en una ventana temporal de **0 a 300 picosegundos (ps)** a una frecuencia visual de 28 GHz, enseñando la modulación y fase de 3 símbolos adyacentes suavizados.
    - *Diagrama de Constelación I/Q QAM*: Dibuja el plano complejo Cartesiano en fase (I) y cuadratura (Q). Implementa **circunferencias blancas de referencia transparentes** (`borderColor: "rgba(255,255,255,0.75)"`, `borderWidth: 1.2`) como objetivos de calibración. Los **150 símbolos de señal recibidos** se dispersan de forma Gaussiana proporcional al SINR/EVM (%) calculado para el receptor en sus 3 ubicaciones clave: *Excelente (Cercano - 25m)*, *Medio (Intermedio - 80m)* y *Borde de Celda (Límite Rc)*.

### 📑 Tab 5: Exportación Directa a XIRIO (Formato GIS)
*   Genera de forma automatizada la lista completa de estaciones base calculadas para Pasto en formato tabular CSV codificado en UTF-8 y descargable directamente en Streamlit.
*   **Parámetros Xirio Mapeados**: Nombre del elemento (`gNodeB_Pasto_XXX`), Latitud decimal, Longitud decimal, Altura de la antena (m), Ángulo de inclinación (Tilt = 0°), Ángulo de Azimut sectorizado (0° y 180°), Frecuencia central en MHz, Ancho de banda (MHz), Potencia de transmisión en dBm, Ganancia de antena en dBi, y Tipo de tecnología de red.

---

## 🛠️ Parámetros Técnicos y Obligatorios de Simulación

El sistema responde de manera paramétrica y estricta a los siguientes valores normalizados para la planeación RF:

| Categoría | Parámetro Técnico | Valor de Simulación | Detalle y Normativa |
| :--- | :--- | :--- | :--- |
| **Espectro** | Frecuencia Central | **31.2 GHz** | Banda 29 GHz – 33.4 GHz |
| | Ancho de Banda de Canal | **400 MHz** | Canal de alta capacidad en FR2 |
| | Numerología (μ) | **3 (Principal)**, 2 y 1 | SCS de 120, 60 y 30 kHz |
| **TDD** | Distribución por Slot | **8 DL / 3 UL / 3 GP** | Slot de 14 símbolos OFDM (0.5 ms RTT) |
| **Potencia** | Transmisor gNodeB (DL) | **42 dBm (16 W)** | Potencia máxima de transmisión en estación |
| | Transmisor Móvil/UE (UL) | **22 dBm (158 mW)**| Potencia típica del terminal de usuario |
| **Antenas** | Altura Estación (Ajustable) | **10.0m – 80.0m** (25m por defecto) | Altura dinámica modificable desde el sidebar |
| | Altura Terminal Móvil | **1.5 metros** | Altura normalizada de operación móvil |
| | Ganancia gNodeB DL / UL | **18 dBi / 2 dBi** | Plano vertical tipo beamforming |
| | Ganancia Terminal (UE) | **2 dBi** | Antena integrada omnidireccional |
| **MIMO** | Configuración MIMO DL | **64x4** (4 Capas) | Ganancia adicional de **2.2 dB** (Activable/Desactivable) |
| | Configuración MIMO UL | **2x4** (2 Capas) | Ganancia adicional de **2.2 dB** (Activable/Desactivable) |
| **Calidad** | Ruido Rx & SINR Mínima | **5 dB & 7.5 dB** | Sensibilidad objetivo para calidad de servicio |

---

## 🧮 Modelado Matemático y Ecuaciones Físicas

### 1. Modelo de Propagación de Trayecto Exterior (UIT-R P.1411)
La pérdida por propagación ($PL$) en el Valle de Pasto para distancias cortas a nivel de suelo se define mediante la ecuación site-general:

$$PL(d, f) = 10 \alpha \log_{10}(d) + \beta + 10 \gamma \log_{10}(f_{GHz}) + A_{atmos}$$

Donde los coeficientes empíricos suburbanos configurados en el sistema son:
*   **LoS (Línea de Vista - distancias < 120m):** $\alpha = 2.12$, $\beta = 29.2$, $\gamma = 2.11$
*   **NLoS (Sin Línea de Vista - distancias >= 120m):** $\alpha = 4.00$, $\beta = 10.2$, $\gamma = 2.30$

Y $A_{atmos}$ es la atenuación por gases atmosféricos ($0.12$ dB/km) y la atenuación por lluvia calculada bajo el modelo **UIT-R P.838**:

$$A_{lluvia} = k \cdot R^\alpha \approx 0.224 \cdot R^{1.012} \quad \text{[dB/km]}$$

*Donde $R = 25$ mm/h representa una tasa de precipitación intensa típica del clima andino.*

### 2. Patrón de Directividad Horizontal de Antena Sectorial (3GPP)
El lóbulo horizontal de radiación para los sectores Norte y Sur se modela a partir de la directividad angular $\phi$:

$$G_H(\phi) = -\min\left(12 \left( \frac{\phi - \phi_{azimuth}}{\phi_{3dB}} \right)^2, FBR\right)$$

*Donde el ancho de haz a media potencia $\phi_{3dB} = 90^\circ$ y la relación frente-atrás $FBR = 25$ dB.*

### 3. Estimación de Dispersión Gaussiana por EVM (%)
La perturbación de los puntos en el plano complejo I/Q para representar la interferencia del espacio libre se calcula mediante el desvío estándar de ruido complejo $\sigma$ deducido de la SINR recibida en el terminal:

$$\sigma = 10^{-\frac{SINR_{dB}}{20}}$$

$$EVM(\%) = \sigma \times 100\%$$

---

## ⚡ Tecnologías y Optimización de Rendimiento

1.  **Filtro Geográfico Dinámico de Cercanía**: Para evitar evaluar millones de operaciones redundantes al calcular la SINR e interferencia de Pasto ($3,025$ píxeles de grid $\times$ $1,332$ celdas $\times$ $2$ sectores), se implementó un filtro de umbral en Python que pre-selecciona únicamente las celdas en un delta radial de $0.015^\circ$ ($\approx 1.6$ km) del receptor, bajando el tiempo de procesamiento de 30 segundos a **menos de 0.1 segundos**.
2.  **Leaflet Canvas Rendering**: Mediante plugins de Leaflet, se fuerza el dibujado de los markers e interferencias directo en el Canvas Renderer de HTML5 en vez de generar miles de nodos DOM, asegurando sub-segundo en render e interactividad en móviles.
3.  **Encapsulado por Confirmación (⚡ Formulario Sidebar)**: Todas las variables laterales se administran dentro de un `st.sidebar.form` de Streamlit. Modificar cualquier control no gatilla recálculos involuntarios. Los cálculos de cobertura masivos solo inician al pulsar "⚡ Calcular Despliegue".
4.  **Optimización de Payload WebGL**: Al normalizar el terreno a un grid de $20 \times 20$ y truncar los floats a 1 decimal en Python, redujimos el peso de la cadena HTML en un **90%** (de 120KB a 12KB). Esto evita que el navegador Edge/Chrome bloquee el iframe por URLs de datos excesivamente largas, asegurando que el relieve tridimensional cargue de forma instantánea y estable en cualquier GPU.

---

## 🚀 Instrucciones de Ejecución

Para iniciar el planificador interactivo en su servidor local, siga estos pasos:

### 1. Instalación de Dependencias
Ejecute la instalación de librerías esenciales en su consola de comandos:
```bash
pip install streamlit pandas folium streamlit-folium numpy
```

### 2. Lanzar el Servidor Local
Ejecute el siguiente comando en la carpeta raíz del proyecto (`C:\projects\personalprojects\mmwave`):
```bash
streamlit run app.py
```

### 3. Acceso en el Navegador
Abra su navegador de preferencia e ingrese a la siguiente dirección local:
👉 **[http://localhost:8501](http://localhost:8501)**
