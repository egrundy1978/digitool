import streamlit as st
from fpdf import FPDF
import io
from datetime import datetime

st.set_page_config(
    page_title="Diagnóstico Digital + IA | Micro y Pequeña Empresa Bolivia",
    page_icon="🇧🇴",
    layout="centered"
)

# ====================== DATOS ======================
PREGUNTAS = {
    "R": [
        ("R1", "Tengo claro qué quiero mejorar en mi negocio este año: más ventas, menos pérdidas o menos horas de trabajo"),
        ("R2", "Sé cuánto gano al mes con el negocio, separado de los gastos de mi casa"),
        ("R3", "Hay una persona a cargo de decidir qué aplicaciones o herramientas usamos"),
    ],
    "V": [
        ("V1", "Mis clientes me encuentran o me escriben por WhatsApp, Facebook, TikTok, Google u otro canal digital"),
        ("V2", "Anoto pedidos y consultas en un lugar fijo (cuaderno, hoja de cálculo o sistema), no solo en la memoria o en el chat"),
        ("V3", "Puedo cobrar por QR, transferencia o billetera móvil y al final del día reviso que lo cobrado coincida con lo vendido"),
    ],
    "P": [
        ("P1", "Registro las ventas y las compras todos los días, en cuaderno, Excel o sistema"),
        ("P2", "Sé cuánto inventario tengo o qué trabajos están pendientes sin contar a mano cada vez"),
        ("P3", "Si yo faltara una semana, el negocio seguiría funcionando porque el trabajo está explicado o anotado"),
    ],
    "D": [
        ("D1", "Los datos de mis clientes y proveedores están en un solo lugar y no se pierden si cambio de teléfono"),
        ("D2", "Una vez al mes miro mis números (ventas, gastos, productos que más salen) para decidir qué hacer"),
        ("D3", "No escribo el mismo dato dos veces en lugares distintos"),
    ],
    "T": [
        ("T1", "Tengo internet o datos móviles suficientes para trabajar donde atiendo o produzco"),
        ("T2", "Uso herramientas digitales para algo más que chatear: facturar, llevar cuentas, controlar inventario o agendar"),
        ("T3", "Mis cuentas importantes están a nombre del negocio o del dueño, no en el teléfono personal de un empleado"),
    ],
    "G": [
        ("G1", "Yo y mi equipo sabemos usar bien las herramientas que tenemos"),
        ("G2", "Mi equipo está dispuesto a probar formas nuevas de trabajar"),
        ("G3", "En el último año alguien del equipo aprendió algo digital nuevo (curso, taller o tutorial)"),
    ],
    "S": [
        ("S1", "Tengo copia de seguridad de lo importante (ventas, clientes, cuentas) fuera del teléfono o de la computadora"),
        ("S2", "Las claves no se comparten por chat y cada persona entra con su propio usuario cuando se puede"),
        ("S3", "Sé qué sistema de facturación me corresponde según el SIN y lo uso, o estoy ordenándolo"),
    ],
}

IA_PREGUNTAS = [
    ("IA1", "Yo o alguien de mi equipo usa asistentes de IA para redactar, traducir, responder clientes o hacer cuentas"),
    ("IA2", "Cuando usamos IA no pegamos datos privados de clientes ni precios internos en herramientas públicas"),
    ("IA3", "Puedo decir en qué tarea la IA me ahorraría más tiempo y quién me ayudaría a probarla"),
]

NOMBRES_AREAS = {
    "R": "Rumbo",
    "V": "Clientes y ventas",
    "P": "Procesos",
    "D": "Datos",
    "T": "Tecnología",
    "G": "Gente",
    "S": "Seguridad y cumplimiento",
}

OPCIONES = {
    0: "No / No existe",
    1: "A veces / Sin orden",
    2: "Sí, en parte",
    3: "Sí, siempre / Está establecido"
}

def calcular_puntaje(respuestas):
    resultados = {}
    for area, preguntas in PREGUNTAS.items():
        puntos = []
        for codigo, _ in preguntas:
            val = respuestas.get(codigo)
            if val is not None and val != -1:  # -1 = No responde
                puntos.append(val)
        if puntos:
            max_posible = len(puntos) * 3
            resultados[area] = round((sum(puntos) / max_posible) * 100)
        else:
            resultados[area] = None
    return resultados

def nivel_madurez(puntaje):
    if puntaje is None:
        return "Sin datos"
    if puntaje <= 25:
        return "1. Informal"
    elif puntaje <= 50:
        return "2. Ordenado"
    elif puntaje <= 75:
        return "3. Conectado"
    else:
        return "4. Inteligente"

def generar_prioridades(resultados):
    prioridades = []
    # Reglas simples basadas en el documento
    if resultados.get("D", 100) < 45 or resultados.get("P", 100) < 45:
        prioridades.append(("Hacer ya", "Ordenar el registro diario de ventas/compras y la conciliación de cobros por QR"))
    if resultados.get("V", 100) < 50:
        prioridades.append(("Hacer ya", "Crear un lugar fijo para anotar pedidos (aunque sea Excel o cuaderno) y dejar de depender solo del chat"))
    if resultados.get("S", 100) < 40:
        prioridades.append(("Hacer ya", "Hacer una copia de seguridad de clientes y ventas fuera del teléfono"))
    if resultados.get("T", 100) < 50 and resultados.get("G", 100) >= 50:
        prioridades.append(("Hacer después", "Elegir una herramienta simple de facturación o inventario que se conecte con lo que ya usas"))
    if len(prioridades) < 3:
        prioridades.append(("Hacer después", "Definir una persona responsable de las herramientas digitales (aunque sea el dueño)"))
    if len(prioridades) < 3:
        prioridades.append(("No por ahora", "Comprar sistemas caros o IA avanzada antes de ordenar lo básico"))
    return prioridades[:3]

# ====================== INTERFAZ ======================
st.title("Diagnóstico de Transformación Digital e IA")
st.caption("Versión Micro y Pequeña Empresa · Bolivia · Gratuito")

st.info("""
Este diagnóstico **no es una auditoría** ni se comparte con el SIN.  
Sirve para que veas claramente dónde estás y qué puedes mejorar este mes.
""")

# Datos del negocio
with st.expander("1. Datos del negocio (opcional pero recomendado)", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        nombre = st.text_input("Tu nombre o del negocio")
        ciudad = st.text_input("Ciudad")
    with col2:
        whatsapp = st.text_input("WhatsApp (para enviarte el resultado)")
        tamano = st.selectbox("Tamaño aproximado", ["1-5 personas", "6-10 personas", "11-19 personas", "Prefiero no decir"])

# Cuestionario
st.subheader("2. Cuestionario (responde con honestidad)")

respuestas = {}
for area, lista in PREGUNTAS.items():
    st.markdown(f"### {NOMBRES_AREAS[area]}")
    for codigo, texto in lista:
        respuestas[codigo] = st.radio(
            f"**{codigo}** — {texto}",
            options=[-1, 0, 1, 2, 3],
            format_func=lambda x: "Prefiero no responder" if x == -1 else OPCIONES[x],
            horizontal=True,
            key=codigo
        )

st.markdown("### Módulo IA (opcional)")
for codigo, texto in IA_PREGUNTAS:
    respuestas[codigo] = st.radio(
        f"**{codigo}** — {texto}",
        options=[-1, 0, 1, 2, 3],
        format_func=lambda x: "Prefiero no responder" if x == -1 else OPCIONES[x],
        horizontal=True,
        key=codigo
    )

# Calcular
if st.button("Calcular mi diagnóstico", type="primary", use_container_width=True):
    resultados = calcular_puntaje(respuestas)
    
    # Puntaje IA aparte
    ia_puntos = [respuestas[c] for c, _ in IA_PREGUNTAS if respuestas.get(c) not in (None, -1)]
    ia_score = round((sum(ia_puntos) / (len(ia_puntos)*3)) * 100) if ia_puntos else None

    st.success("¡Listo! Aquí tienes tu resultado")
    
    # Mostrar resultados
    st.subheader("Resultado por área")
    cols = st.columns(4)
    for i, (area, puntaje) in enumerate(resultados.items()):
        with cols[i % 4]:
            nivel = nivel_madurez(puntaje)
            st.metric(NOMBRES_AREAS[area], f"{puntaje if puntaje is not None else '—'} pts", nivel)

    if ia_score is not None:
        st.metric("Módulo IA", f"{ia_score} pts", nivel_madurez(ia_score))

    # Prioridades
    st.subheader("Tus 3 prioridades recomendadas")
    prioridades = generar_prioridades(resultados)
    for tipo, texto in prioridades:
        if tipo == "Hacer ya":
            st.error(f"**{tipo}** → {texto}")
        elif tipo == "Hacer después":
            st.warning(f"**{tipo}** → {texto}")
        else:
            st.info(f"**{tipo}** → {texto}")

    st.markdown("---")
    st.markdown("""
    **Siguiente paso recomendado**  
    Este es solo el diagnóstico automático.  
    Si quieres que te ayude a bajar esto a un **plan concreto de 90 días** (qué hacer esta semana, qué herramientas baratas usar y cómo medir el avance), escríbeme por WhatsApp.
    """)

    if whatsapp:
        st.link_button("Escribirme por WhatsApp", f"https://wa.me/591{whatsapp.replace(' ','').replace('+','')}", use_container_width=True)

# Footer
st.markdown("---")
st.caption("Metodología adaptada a Bolivia · Basada en marcos internacionales (EU DMA, MIT CISR, etc.) · Versión gratuita para micro y pequeña empresa")
