"""
Script auxiliar: genera la documentación del proyecto PortafolioIA en formato .docx
Ejecutar una sola vez: py generar_documentacion.py
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

DOC_PATH = os.path.join(os.path.dirname(__file__), "Documentacion_PortafolioIA.docx")

# ─── helpers ──────────────────────────────────────────────────────────────────

def set_font(run, bold=False, italic=False, size=None, color=None, name=None):
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor(*color)
    if name:
        run.font.name = name

def titulo(doc, texto, nivel=1):
    p = doc.add_heading(texto, level=nivel)
    for run in p.runs:
        run.font.color.rgb = RGBColor(26, 82, 118)   # azul portafolio
    return p

def subtitulo(doc, texto):
    return titulo(doc, texto, nivel=2)

def sub2(doc, texto):
    return titulo(doc, texto, nivel=3)

def parrafo(doc, texto, bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix + " ")
        set_font(r, bold=True)
    p.add_run(texto)
    p.paragraph_format.space_after = Pt(4)
    return p

def code_block(doc, texto):
    """Agrega un bloque de código con fuente monoespaciada y fondo gris simulado."""
    for linea in texto.strip().split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(linea if linea else " ")
        set_font(r, name="Courier New", size=9, color=(60, 60, 60))
    doc.add_paragraph()  # espacio después del bloque

def bullet(doc, texto, bold_part=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_part:
        r = p.add_run(bold_part)
        set_font(r, bold=True)
        p.add_run(" – " + texto)
    else:
        p.add_run(texto)
    p.paragraph_format.space_after = Pt(2)
    return p

def tabla_simple(doc, headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for run in hdr[i].paragraphs[0].runs:
            run.bold = True
        hdr[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        # fondo azul claro
        tc = hdr[i]._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "D6EAF8")
        tcPr.append(shd)
    for r_i, row in enumerate(rows):
        cells = t.rows[r_i + 1].cells
        for c_i, val in enumerate(row):
            cells[c_i].text = val
    doc.add_paragraph()

# ─── construcción del documento ───────────────────────────────────────────────

doc = Document()

# ── Márgenes ──
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3)
    section.right_margin  = Cm(2.5)

# ═══════════════════════════════════════════════════════════════════════════════
# PORTADA
# ═══════════════════════════════════════════════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("PORTAFOLIO IA")
set_font(r, bold=True, size=28, color=(26, 82, 118))

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Asistente Conversacional para la Generación\nAutomática de Portafolios Universitarios")
set_font(r, size=14, color=(41, 128, 185))

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Documentación Técnica del Proyecto")
set_font(r, bold=True, size=12)

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Ingeniería en Sistemas Computacionales\nAsignatura: Traductores de Lenguaje\n2026")
set_font(r, size=11, color=(80, 80, 80))

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════════
# 1. INTRODUCCIÓN
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "1. Introducción")

parrafo(doc,
    "PortafolioIA es una aplicación web que permite a estudiantes universitarios "
    "generar su portafolio académico de manera interactiva a través de un chatbot. "
    "El sistema guía al alumno mediante una conversación, recopila información sobre "
    "su autobiografía, proyectos y actividades por año, y cosmovisión, y produce un "
    "portafolio HTML autocontenido, editable y descargable.")

parrafo(doc,
    "El proyecto integra conceptos de autómatas finitos (máquina de estados), "
    "análisis léxico (expresiones regulares), procesamiento de lenguaje natural "
    "básico (mejora de texto) y generación de código HTML/CSS/JS, dentro de una "
    "arquitectura cliente-servidor con Flask.")

# ═══════════════════════════════════════════════════════════════════════════════
# 2. DESCRIPCIÓN GENERAL
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "2. Descripción General del Sistema")

parrafo(doc,
    "El sistema tiene dos componentes principales:")

bullet(doc,
    "Interfaz web de chat (navegador) donde el usuario escribe sus respuestas, "
    "sube fotos y recibe el portafolio generado.",
    "Front-end")
bullet(doc,
    "Servidor Flask que aloja el chatbot, procesa las entradas, persiste sesiones "
    "y sirve el portafolio HTML generado.",
    "Back-end")

doc.add_paragraph()
parrafo(doc, "El flujo general del sistema es:")

bullet(doc, "El usuario abre la aplicación en el navegador.")
bullet(doc, "El chatbot lo guía pregunta a pregunta (nombre, semestre, autobiografía, proyectos, actividades, cosmovisión).")
bullet(doc, "Después de cada sección de texto, el chatbot ofrece subir fotos de evidencia.")
bullet(doc, "Al finalizar, el usuario elige una plantilla visual y el sistema genera el HTML.")
bullet(doc, "El portafolio se abre automáticamente en modo edición, permite reordenar bloques (drag & drop), editar texto y descargar el archivo.")

# ═══════════════════════════════════════════════════════════════════════════════
# 3. ARQUITECTURA
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "3. Arquitectura del Proyecto")

subtitulo(doc, "3.1 Estructura de Archivos")

tabla_simple(doc,
    ["Archivo / Carpeta", "Descripción"],
    [
        ["app.py",                  "Servidor Flask. Define las rutas HTTP y la persistencia de sesiones."],
        ["chatbot.py",              "Máquina de estados del chatbot. Controla el flujo de la conversación."],
        ["generator.py",            "Generador del portafolio HTML. Contiene el CSS, JS y plantillas."],
        ["templates/index.html",    "Plantilla HTML principal de la interfaz de chat."],
        ["static/css/style.css",    "Estilos de la interfaz de chat."],
        ["static/js/chat.js",       "Lógica del cliente: envío de mensajes, subida de fotos, renderizado."],
        ["requirements.txt",        "Dependencias Python (Flask ≥ 3.0)."],
        ["sessions_data.json",      "Almacenamiento persistente de sesiones (generado en ejecución)."],
    ]
)

subtitulo(doc, "3.2 Diagrama de Capas")

code_block(doc, """
┌─────────────────────────────────────────┐
│           Navegador (Cliente)            │
│  index.html + style.css + chat.js        │
│  • Interfaz de chat                      │
│  • Subida de fotos (base64)              │
│  • Vista del portafolio generado         │
└────────────────┬────────────────────────┘
                 │  HTTP (JSON / multipart)
┌────────────────▼────────────────────────┐
│           Flask  (app.py)               │
│  /chat   /upload  /upload_images        │
│  /portfolio/<id>  /reset                │
│  Persistencia → sessions_data.json      │
└────────┬───────────────┬────────────────┘
         │               │
┌────────▼──────┐ ┌──────▼────────────────┐
│  chatbot.py   │ │     generator.py       │
│  Máquina de   │ │  PortfolioGenerator    │
│  estados      │ │  + mejoradores texto   │
└───────────────┘ └────────────────────────┘
""")

# ═══════════════════════════════════════════════════════════════════════════════
# 4. MÓDULO app.py
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "4. Módulo app.py — Servidor Flask")

parrafo(doc,
    "app.py es el punto de entrada del servidor. Configura Flask, gestiona las sesiones "
    "en memoria y en disco, y expone los endpoints HTTP.")

subtitulo(doc, "4.1 Persistencia de Sesiones")

parrafo(doc,
    "Las sesiones se mantienen en un diccionario en memoria (sessions) y se respaldan "
    "en el archivo sessions_data.json. Esto permite que las conversaciones sobrevivan "
    "reinicios del servidor.")

code_block(doc, """\
SESSION_STORE = os.path.join(os.path.dirname(__file__), 'sessions_data.json')

def _save_session(session_id, bot):
    store = _load_store()
    store[session_id] = {'state': bot.state, 'data': bot.data}
    json.dump(store, f, ensure_ascii=False)

def _restore_session(session_id) -> Chatbot:
    store = _load_store()
    if session_id in store:
        bot = Chatbot()
        bot.state = store[session_id]['state']
        bot.data  = store[session_id]['data']
        return bot
    return Chatbot()
""")

subtitulo(doc, "4.2 Endpoints HTTP")

tabla_simple(doc,
    ["Método", "Ruta", "Descripción"],
    [
        ["GET",  "/",                    "Sirve la interfaz de chat (index.html)."],
        ["POST", "/chat",                "Recibe un mensaje de texto, lo pasa al chatbot y retorna la respuesta."],
        ["POST", "/upload",              "Recibe un archivo HTML de portafolio existente y pre-carga sus datos."],
        ["POST", "/upload_images",       "Recibe una lista de imágenes base64 para un campo específico."],
        ["GET",  "/portfolio/<id>",      "Sirve el portafolio HTML generado por su identificador único."],
        ["POST", "/reset",               "Elimina la sesión del usuario (memoria y disco)."],
    ]
)

subtitulo(doc, "4.3 Flujo del Endpoint /chat")

bullet(doc, "Recupera o crea la sesión del usuario por session_id.")
bullet(doc, "Llama a bot.process(user_msg) y obtiene la respuesta.")
bullet(doc, "Si la respuesta indica done=True, llama a bot.generate_portfolio() y guarda el HTML.")
bullet(doc, "Retorna JSON con: message, state, done, options, photo_upload, portfolio_url (si terminó).")

# ═══════════════════════════════════════════════════════════════════════════════
# 5. MÓDULO chatbot.py
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "5. Módulo chatbot.py — Máquina de Estados")

parrafo(doc,
    "La clase Chatbot implementa un autómata finito determinista (AFD) que controla "
    "el flujo de la conversación. Cada estado representa una etapa del proceso de "
    "recopilación de información.")

subtitulo(doc, "5.1 Flujo Dinámico de Estados")

parrafo(doc,
    "El flujo de estados no es fijo: se adapta al semestre del alumno. "
    "Si el alumno está en semestre 3 o 4, el portafolio tendrá Competencias I y II "
    "(años 1 y 2); si está en semestre 5 o 6, tendrá las tres.")

code_block(doc, """\
@property
def flow(self):
    año = self.data.get('año', 1)
    steps = ['INICIO', 'NOMBRE', 'SEMESTRE', 'AUTOBIOGRAFIA', 'FOTOS_BIO']
    for i in range(1, año + 1):
        steps += [f'PROYECTOS_{i}', f'FOTOS_APLI_{i}',
                  f'ACTIVIDADES_{i}', f'FOTOS_INT_{i}']
    steps += ['COSMOVISION', 'FOTOS_COSMOS', 'PLANTILLA', 'DONE']
    return steps
""")

subtitulo(doc, "5.2 Tabla de Estados")

tabla_simple(doc,
    ["Estado", "Descripción", "Campo guardado"],
    [
        ["INICIO",        "Espera la palabra clave para comenzar.",           "—"],
        ["NOMBRE",        "Pide el nombre completo del alumno.",              "nombre"],
        ["SEMESTRE",      "Pide el semestre actual (1–6).",                   "semestre, año"],
        ["AUTOBIOGRAFIA", "Pide el texto autobiográfico.",                    "autobiografia"],
        ["FOTOS_BIO",     "Ofrece subir fotos para la autobiografía.",        "fotos_bio"],
        ["PROYECTOS_N",   "Pide los proyectos del año N.",                    "proyectos_N"],
        ["FOTOS_APLI_N",  "Ofrece fotos de evidencia para Aplicación N.",     "fotos_apli_N"],
        ["ACTIVIDADES_N", "Pide las actividades del año N.",                  "actividades_N"],
        ["FOTOS_INT_N",   "Ofrece fotos para Integración N.",                 "fotos_int_N"],
        ["COSMOVISION",   "Pide la reflexión personal.",                      "cosmovision"],
        ["FOTOS_COSMOS",  "Ofrece fotos para la sección de Cosmovisión.",     "fotos_cosmos"],
        ["PLANTILLA",     "Ofrece elegir el estilo visual del portafolio.",   "plantilla"],
        ["DONE",          "Estado final. El portafolio ha sido generado.",    "—"],
    ]
)

subtitulo(doc, "5.3 Avance de Estado (_advance)")

parrafo(doc,
    "El método _advance() recorre el flujo desde el estado actual y salta al siguiente "
    "cuyo campo no esté ya en bot.data. Esto permite que un portafolio pre-cargado "
    "(subido por el usuario) solo solicite los campos faltantes.")

subtitulo(doc, "5.4 Manejo de Fotos")

parrafo(doc,
    "Los estados FOTOS_* no reciben texto: esperan que el cliente envíe las imágenes "
    "a /upload_images. Si el usuario escribe una palabra de omisión "
    "(omitir, saltar, skip, etc.), el estado avanza sin fotos.")

subtitulo(doc, "5.5 Pre-carga desde Portafolio Existente")

parrafo(doc,
    "preload_from_upload(detected) recibe un diccionario con datos extraídos de un HTML "
    "subido, los carga en bot.data y avanza al primer campo faltante. "
    "Retorna un mensaje que indica qué secciones se encontraron y cuáles faltan.")

# ═══════════════════════════════════════════════════════════════════════════════
# 6. MÓDULO generator.py
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "6. Módulo generator.py — Generador de Portafolios")

parrafo(doc,
    "generator.py tiene dos responsabilidades: mejorar el texto que el alumno "
    "escribió informalmente y generar el archivo HTML completo del portafolio.")

subtitulo(doc, "6.1 Mejoradores de Texto")

parrafo(doc,
    "Se aplican tres funciones de mejora antes de insertar el texto en el portafolio:")

bullet(doc,
    "Sustituye expresiones informales por equivalentes formales usando re.sub. "
    "Ejemplo: 'mis papás' → 'mis padres', 'me gusta' → 'me apasiona'.",
    "mejorar_autobiografia / _aplicar_sinonimos")
bullet(doc,
    "Divide el texto en oraciones y agrega conectores discursivos "
    "(Además, Asimismo, Cabe destacar que…) para mejorar la cohesión.",
    "Conectores")
bullet(doc,
    "Introduce una oración introductoria aleatoria y conectores de cierre "
    "(Finalmente, En conclusión…).",
    "mejorar_cosmovision")
bullet(doc,
    "Agrega un preámbulo aleatorio a cada proyecto/actividad "
    "(Como parte de mi formación académica, desarrollé…).",
    "mejorar_item")

subtitulo(doc, "6.2 Plantillas Visuales")

parrafo(doc, "El sistema incluye 9 temas visuales preconfigurables:")

tabla_simple(doc,
    ["Clave", "Nombre", "Descripción"],
    [
        ["clasica",        "Clásica",          "Azul universitario con fondo beige, tipografía Georgia."],
        ["moderna",        "Moderna",          "Fondo oscuro, acentos en rojo neón, tipografía Segoe UI."],
        ["minimalista",    "Minimalista",      "Blanco y azul Material Design, tipografía sans-serif."],
        ["corporate",      "Corporativa",      "Verde bosque oscuro, estilo profesional."],
        ["neumorphism",    "Neumorfismo",      "Sombras suaves sobre gris claro."],
        ["glassmorphism",  "Glassmorfismo",    "Transparencias sobre gradiente púrpura."],
        ["dark-premium",   "Dark Premium",     "Negro con acentos cyan, tipografía monoespaciada."],
        ["academico",      "Académico",        "Granate universitario con dorado, serif clásico."],
        ["tech-startup",   "Tech Startup",     "Azul pizarra oscuro con cyan, estilo moderno."],
    ]
)

subtitulo(doc, "6.3 Generación HTML")

parrafo(doc,
    "La clase PortfolioGenerator recibe el diccionario de datos y produce un HTML "
    "autocontenido con CSS y JavaScript embebidos. El documento no depende de "
    "servidores externos ni CDNs, por lo que puede abrirse y editarse offline.")

parrafo(doc, "El HTML generado incluye las siguientes secciones:")

bullet(doc, "Inicio — banner de portada, foto de perfil y texto de bienvenida.")
bullet(doc, "Autobiografía — texto mejorado con fotos intercaladas.")
bullet(doc, "Aplicación I/II/III — un card por proyecto con fotos de evidencia.")
bullet(doc, "Integración I/II/III — un card por actividad con fotos de evidencia.")
bullet(doc, "Cosmovisión — reflexión personal con fotos.")

subtitulo(doc, "6.4 Sistema de Edición Embebido")

parrafo(doc,
    "El portafolio generado incluye un sistema de edición completo implementado "
    "en JavaScript puro, sin dependencias externas:")

bullet(doc, "Activado automáticamente al abrir el portafolio (toggleEditar en DOMContentLoaded).")
bullet(doc, "Todos los textos son contentEditable en modo edición.")
bullet(doc, "Drag & drop (HTML5 nativo) permite reordenar bloques de texto y fotos.")
bullet(doc, "Las fotos pueden arrastrarse horizontalmente para quedar lado a lado.")
bullet(doc, "Botón ✕ en cada foto para eliminarla en modo edición.")
bullet(doc, "Botón 'Descargar portafolio' genera un HTML limpio sin controles de edición.")

subtitulo(doc, "6.5 Layout de Secciones")

parrafo(doc,
    "Cada sección utiliza un contenedor .section-content con display: flex, "
    "flex-direction: row y flex-wrap: wrap. "
    "Los bloques de texto (.card-sortable) ocupan el 100% del ancho. "
    "Las fotos (.foto-item) son de ancho automático y se ubican lado a lado, "
    "permitiendo que el usuario las arrastre horizontalmente.")

# ═══════════════════════════════════════════════════════════════════════════════
# 7. FRONT-END
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "7. Front-end")

subtitulo(doc, "7.1 Interfaz de Chat (index.html + style.css)")

parrafo(doc,
    "La interfaz divide la pantalla en dos paneles: a la izquierda el chat y "
    "a la derecha el iframe con el portafolio generado (cuando está disponible). "
    "Usa CSS Flexbox. Un fix crítico aplica flex: 1 1 0 y min-height: 0 al "
    "chat-box para evitar que el área de texto desaparezca al crecer el historial.")

subtitulo(doc, "7.2 Lógica del Cliente (chat.js)")

parrafo(doc, "Las funciones principales son:")

tabla_simple(doc,
    ["Función", "Descripción"],
    [
        ["sendMessage()",        "Envía el texto del usuario a /chat y renderiza la respuesta."],
        ["handleFileUpload()",   "Sube un archivo HTML a /upload para pre-cargar un portafolio existente."],
        ["renderPhotoUpload()",  "Muestra la UI de subida de fotos con previsualización de miniaturas."],
        ["handlePhotoSelect()",  "Lee los archivos seleccionados como base64 y los previsualiza."],
        ["submitPhotos()",       "Envía las fotos base64 a /upload_images y avanza la conversación."],
        ["appendMsg()",          "Agrega un mensaje (usuario o bot) al historial visual del chat."],
        ["renderOptions()",      "Muestra los botones de opciones rápidas."],
    ]
)

# ═══════════════════════════════════════════════════════════════════════════════
# 8. PARSER DE PORTAFOLIOS EXISTENTES
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "8. Parser de Portafolios HTML (app.py)")

parrafo(doc,
    "La función parse_portfolio_html(html) intenta extraer datos de un portafolio "
    "HTML existente (del sistema propio o de UMAR). Usa expresiones regulares para "
    "identificar nombre, semestre, autobiografía, proyectos, actividades y cosmovisión.")

parrafo(doc,
    "El parser verifica primero que el archivo contenga al menos 2 palabras clave "
    "de portafolio (portafolio, autobiografía, competencias, cosmovisión) antes de "
    "intentar la extracción. Si el archivo no parece un portafolio, retorna None.")

# ═══════════════════════════════════════════════════════════════════════════════
# 9. INSTALACIÓN Y EJECUCIÓN
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "9. Instalación y Ejecución")

subtitulo(doc, "9.1 Requisitos")

bullet(doc, "Python 3.9 o superior")
bullet(doc, "Flask 3.0 o superior  (pip install flask)")
bullet(doc, "Navegador web moderno (Chrome, Edge, Firefox)")

subtitulo(doc, "9.2 Pasos de Instalación")

code_block(doc, """\
# 1. Clonar o descargar el proyecto
# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar el servidor
python app.py

# 4. Abrir en el navegador
http://127.0.0.1:5000
""")

subtitulo(doc, "9.3 Notas de Configuración")

bullet(doc,
    "use_reloader=False en app.run() evita que Flask reinicie el servidor por "
    "cambios en archivos del sistema (tkinter/__init__.py) que no son del proyecto.")
bullet(doc,
    "Las sesiones se guardan automáticamente en sessions_data.json y sobreviven "
    "reinicios del servidor.")
bullet(doc,
    "Las imágenes se almacenan como cadenas base64 dentro de sessions_data.json "
    "y se embeben directamente en el HTML generado.")

# ═══════════════════════════════════════════════════════════════════════════════
# 10. DIAGRAMA DE FLUJO DE LA CONVERSACIÓN
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "10. Diagrama de Flujo de la Conversación")

code_block(doc, """\
INICIO ──(palabra clave)──► NOMBRE
  │
  ▼
SEMESTRE ──(1-6)──► determina año (1, 2 o 3)
  │
  ▼
AUTOBIOGRAFIA ──► FOTOS_BIO
  │
  ▼ (repite para i = 1 … año)
PROYECTOS_i ──► FOTOS_APLI_i ──► ACTIVIDADES_i ──► FOTOS_INT_i
  │
  ▼
COSMOVISION ──► FOTOS_COSMOS
  │
  ▼
PLANTILLA ──(Clásica/Moderna/Minimalista)──► DONE
  │
  ▼
genera portafolio HTML → sirve en /portfolio/<uuid>
""")

# ═══════════════════════════════════════════════════════════════════════════════
# 11. TECNOLOGÍAS UTILIZADAS
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "11. Tecnologías Utilizadas")

tabla_simple(doc,
    ["Tecnología", "Versión", "Uso en el proyecto"],
    [
        ["Python",          "3.9+",     "Lenguaje principal del servidor."],
        ["Flask",           "3.0+",     "Framework web para el servidor HTTP."],
        ["HTML5",           "—",        "Estructura del chat y del portafolio generado."],
        ["CSS3 / Flexbox",  "—",        "Estilos del chat y del portafolio. Layout responsive."],
        ["JavaScript ES6+", "—",        "Lógica del chat, drag & drop, edición del portafolio."],
        ["JSON",            "—",        "Formato de persistencia de sesiones y comunicación API."],
        ["Base64",          "—",        "Codificación de imágenes para embebido en HTML."],
        ["Regex (re)",      "Python",   "Parser de portafolios HTML y mejora de texto."],
        ["HTML5 DnD API",   "—",        "Drag & drop nativo para reordenar bloques y fotos."],
    ]
)

# ═══════════════════════════════════════════════════════════════════════════════
# 12. CONSIDERACIONES DE DISEÑO
# ═══════════════════════════════════════════════════════════════════════════════
titulo(doc, "12. Consideraciones de Diseño")

subtitulo(doc, "12.1 Portafolio Autocontenido")
parrafo(doc,
    "El HTML generado incluye todo (CSS, JS, imágenes en base64) en un único archivo. "
    "Esto garantiza que el portafolio sea portable: puede enviarse por correo, "
    "subirse a cualquier servidor o abrirse localmente sin perder estilos ni fotos.")

subtitulo(doc, "12.2 Flujo Adaptativo")
parrafo(doc,
    "La máquina de estados recalcula el flujo cada vez que se consulta la propiedad "
    "flow. Así, si el alumno indica semestre 2 (año 1), solo se le pregunta "
    "Competencias I; si indica semestre 5 (año 3), se le preguntan las tres.")

subtitulo(doc, "12.3 Tolerancia a Reinicios")
parrafo(doc,
    "La persistencia en JSON permite que si el servidor se reinicia (por actualización "
    "de código, corte de luz, etc.), el alumno pueda continuar la conversación exactamente "
    "donde la dejó, incluyendo las fotos ya subidas.")

subtitulo(doc, "12.4 Edición No Destructiva")
parrafo(doc,
    "El modo de edición del portafolio opera sobre el DOM del navegador. "
    "El documento original en el servidor no se modifica. Al descargar, "
    "se clona el DOM actual (con todos los cambios del usuario) y se limpia "
    "de controles de edición antes de generar el archivo.")

# ═══════════════════════════════════════════════════════════════════════════════
# Guardar
# ═══════════════════════════════════════════════════════════════════════════════
doc.save(DOC_PATH)
print(f"Documento guardado en:\n  {DOC_PATH}")
