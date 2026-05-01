import re
import random

# ─────────────────────────────────────────────────────────────────────────────
#  Mejoradores de texto
# ─────────────────────────────────────────────────────────────────────────────

# Sustituciones (informal → formal) aplicadas antes de añadir conectores
PALABRAS_FORMALES = [
    ('mis papás',       'mis padres'),
    ('mis papas',       'mis padres'),
    ('mi mamá',         'mi madre'),
    ('mi papá',         'mi padre'),
    ('mis amigos',      'mis compañeros y amigos'),
    ('me gusta mucho',  'me apasiona'),
    ('me gustan mucho', 'disfruto ampliamente de'),
    ('me gusta',        'me apasiona'),
    ('me gustan',       'disfruto de'),
    ('quiero ser',      'tengo como meta convertirme en'),
    ('quiero',          'aspiro a'),
    ('hice',            'desarrollé'),
    ('fue muy',         'resultó sumamente'),
    ('fui muy',         'fui considerablemente'),
    ('empecé',          'comencé'),
    ('empece',          'comencé'),
    ('aprendí a',       'tuve la oportunidad de aprender a'),
    ('aprendí',         'adquirí conocimientos en'),
    ('trabajé en',      'colaboré activamente en'),
    ('viví en',         'residí en'),
    ('estudié en',      'cursé mis estudios en'),
    ('fui a',           'asistí a'),
    ('cosas',           'aspectos'),
    ('muchas cosas',    'múltiples aspectos'),
    ('mucho',           'en gran medida'),
    ('muy bueno',       'sumamente valioso'),
    ('bueno',           'positivo'),
    ('porqué',          'dado que'),
    ('porque',          'dado que'),
    ('también',         'asimismo'),
    ('siempre',         'de manera constante'),
    ('conocí',          'tuve el agrado de conocer a'),
    ('nací en',         'nací en la ciudad de'),
]

DESARROLLOS = [
    'Además', 'Asimismo', 'Por otra parte', 'De igual manera',
    'Cabe destacar que', 'Es importante mencionar que', 'Posteriormente',
    'Al mismo tiempo', 'En ese contexto', 'Del mismo modo',
    'Por otro lado', 'En cuanto a mi formación',
]
CIERRES = [
    'Finalmente', 'En conclusión', 'Para concluir', 'En resumen',
    'Como reflexión final', 'En definitiva',
]
INTROS_COSMOS = [
    'Mi paso por la universidad ha sido una experiencia transformadora. ',
    'La vida universitaria me ha enseñado lecciones invaluables. ',
    'Este período académico ha marcado profundamente mi desarrollo personal. ',
    'Cada semestre ha contribuido a moldear la persona que soy hoy. ',
]
INTROS_PROYECTO = [
    'Como parte de mi formación académica, desarrollé ',
    'Durante el ciclo escolar tuve la oportunidad de trabajar en ',
    'En el área de proyectos, elaboré ',
    'Como aplicación de los conocimientos adquiridos, construí ',
]
INTROS_ACTIVIDAD = [
    'Participé activamente en ',
    'Tuve la valiosa oportunidad de vivir ',
    'Como parte de las actividades universitarias, viví ',
    'Entre las experiencias más enriquecedoras destaca ',
]

SEMESTRES_TEXTO = ['primero','segundo','tercero','cuarto','quinto','sexto']


def _aplicar_sinonimos(texto):
    resultado = texto
    for informal, formal in PALABRAS_FORMALES:
        resultado = re.sub(re.escape(informal), formal, resultado, flags=re.IGNORECASE)
    return resultado


def _dividir_oraciones(texto):
    partes = re.split(r'(?<=[.!?])\s+', texto.strip())
    return [p.strip() for p in partes if p.strip()]


def _limpiar(s):
    s = s.strip()
    if s and s[-1] not in '.!?':
        s += '.'
    return s[0].upper() + s[1:] if s else s


def _conector(lista, usados):
    disp = [c for c in lista if c not in usados]
    if not disp:
        usados.clear(); disp = lista
    c = random.choice(disp)
    usados.add(c)
    return c


def mejorar_autobiografia(texto):
    texto = _aplicar_sinonimos(texto)
    ors = _dividir_oraciones(texto)
    if not ors:
        return texto
    usados = set()
    res = []
    for i, s in enumerate(ors):
        s = _limpiar(s)
        if i == 0:
            res.append(s)
        elif i == len(ors) - 1 and len(ors) > 2:
            c = _conector(CIERRES, usados)
            res.append(f'{c}, {s[0].lower()}{s[1:]}')
        elif i % 3 == 1:
            c = _conector(DESARROLLOS, usados)
            res.append(f'{c}, {s[0].lower()}{s[1:]}')
        else:
            res.append(s)
    return ' '.join(res)


def mejorar_cosmovision(texto):
    texto = _aplicar_sinonimos(texto)
    ors = _dividir_oraciones(texto)
    if not ors:
        return texto
    usados = set()
    res = [random.choice(INTROS_COSMOS)]
    for i, s in enumerate(ors):
        s = _limpiar(s)
        if i == len(ors) - 1:
            c = _conector(CIERRES, usados)
            res.append(f'{c}, {s[0].lower()}{s[1:]}')
        elif i % 2 == 1:
            c = _conector(DESARROLLOS, usados)
            res.append(f'{c}, {s[0].lower()}{s[1:]}')
        else:
            res.append(s)
    return ' '.join(res)


def mejorar_item(texto, intros):
    texto = _aplicar_sinonimos(_limpiar(texto.strip()))
    intro = random.choice(intros)
    return intro + texto[0].lower() + texto[1:]


# ─────────────────────────────────────────────────────────────────────────────
#  Temas
# ─────────────────────────────────────────────────────────────────────────────

THEMES = {
    'clasica': {
        'bg':'#f5f0e8','nav_bg':'#ffffff','nav_text':'#1a5276',
        'nav_hover':'#2980b9','accent':'#1a5276','card_bg':'#fffff0',
        'card_border':'#d4c9a8','text':'#2c2c2c','heading':'#1a5276',
        'hero_bg':'linear-gradient(135deg,#1a5276 0%,#2980b9 100%)',
        'hero_text':'#ffffff','tag_bg':'#d6eaf8','tag_text':'#1a5276',
        'font':"'Georgia',serif",'edit_outline':'#2980b9',
        'edit_bar':'#1a3a5c','edit_bar_text':'#ffffff',
    },
    'moderna': {
        'bg':'#0f0f1a','nav_bg':'#16213e','nav_text':'#e0e0e0',
        'nav_hover':'#e94560','accent':'#e94560','card_bg':'#1a1a2e',
        'card_border':'#e94560','text':'#c8c8d8','heading':'#e94560',
        'hero_bg':'linear-gradient(135deg,#0f3460 0%,#e94560 100%)',
        'hero_text':'#ffffff','tag_bg':'#0f3460','tag_text':'#e94560',
        'font':"'Segoe UI',sans-serif",'edit_outline':'#e94560',
        'edit_bar':'#2c0a15','edit_bar_text':'#ffffff',
    },
    'minimalista': {
        'bg':'#f8f9fa','nav_bg':'#ffffff','nav_text':'#333',
        'nav_hover':'#2196f3','accent':'#2196f3','card_bg':'#ffffff',
        'card_border':'#e0e0e0','text':'#555','heading':'#222',
        'hero_bg':'linear-gradient(135deg,#2196f3 0%,#21cbf3 100%)',
        'hero_text':'#ffffff','tag_bg':'#e3f2fd','tag_text':'#1565c0',
        'font':"'Helvetica Neue',Arial,sans-serif",'edit_outline':'#2196f3',
        'edit_bar':'#0d47a1','edit_bar_text':'#ffffff',
    },
    'corporate': {
        'bg':'#f5f7fa','nav_bg':'#1a472a','nav_text':'#e8f5e9',
        'nav_hover':'#ffd700','accent':'#2e7d32','card_bg':'#ffffff',
        'card_border':'#c8e6c9','text':'#2c3e50','heading':'#1a472a',
        'hero_bg':'linear-gradient(135deg, #1a472a 0%, #2e7d32 100%)',
        'hero_text':'#ffffff','tag_bg':'#e8f5e9','tag_text':'#2e7d32',
        'font':"'Roboto', 'Segoe UI', sans-serif",'edit_outline':'#4caf50',
        'edit_bar':'#1b5e20','edit_bar_text':'#ffffff',
    },
    'neumorphism': {
        'bg':'#e0e5ec','nav_bg':'#e0e5ec','nav_text':'#2d4059',
        'nav_hover':'#f07b3f','accent':'#f07b3f','card_bg':'#e0e5ec',
        'card_border':'#cbd0d8','text':'#2d4059','heading':'#ea5455',
        'hero_bg':'linear-gradient(135deg, #2d4059 0%, #ea5455 100%)',
        'hero_text':'#ffffff','tag_bg':'#e0e5ec','tag_text':'#ea5455',
        'font':"'Poppins', 'Segoe UI', sans-serif",'edit_outline':'#f07b3f',
        'edit_bar':'#1e2a3a','edit_bar_text':'#ffffff',
    },
    'glassmorphism': {
        'bg':'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'nav_bg':'rgba(255,255,255,0.1)','nav_text':'#ffffff',
        'nav_hover':'#ffd700','accent':'#f093fb','card_bg':'rgba(255,255,255,0.15)',
        'card_border':'rgba(255,255,255,0.2)','text':'#ffffff','heading':'#ffd700',
        'hero_bg':'linear-gradient(135deg, rgba(102,126,234,0.9) 0%, rgba(118,75,162,0.9) 100%)',
        'hero_text':'#ffffff','tag_bg':'rgba(255,255,255,0.25)','tag_text':'#ffffff',
        'font':"'Inter', 'Segoe UI', sans-serif",'edit_outline':'#ffd700',
        'edit_bar':'#2d1b4e','edit_bar_text':'#ffffff',
    },
    'dark-premium': {
        'bg':'#0a0a0a','nav_bg':'#1a1a1a','nav_text':'#888888',
        'nav_hover':'#00d4ff','accent':'#00d4ff','card_bg':'#141414',
        'card_border':'#2a2a2a','text':'#cccccc','heading':'#ffffff',
        'hero_bg':'linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%)',
        'hero_text':'#00d4ff','tag_bg':'#00d4ff20','tag_text':'#00d4ff',
        'font':"'Fira Code', 'Courier New', monospace",'edit_outline':'#00d4ff',
        'edit_bar':'#0d0d0d','edit_bar_text':'#00d4ff',
    },
    'academico': {
        'bg':'#faf6f0','nav_bg':'#800000','nav_text':'#f5deb3',
        'nav_hover':'#ffd700','accent':'#800000','card_bg':'#fffff8',
        'card_border':'#d4b896','text':'#333333','heading':'#800000',
        'hero_bg':'linear-gradient(135deg, #800000 0%, #a00000 100%)',
        'hero_text':'#ffd700','tag_bg':'#f5deb3','tag_text':'#800000',
        'font':"'Georgia', 'Times New Roman', serif",'edit_outline':'#800000',
        'edit_bar':'#6d0000','edit_bar_text':'#ffd700',
    },
    'tech-startup': {
        'bg':'#0f172a','nav_bg':'#1e293b','nav_text':'#94a3b8',
        'nav_hover':'#38bdf8','accent':'#38bdf8','card_bg':'#1e293b',
        'card_border':'#334155','text':'#cbd5e1','heading':'#38bdf8',
        'hero_bg':'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)',
        'hero_text':'#38bdf8','tag_bg':'#38bdf820','tag_text':'#38bdf8',
        'font':"'Inter', 'Segoe UI', sans-serif",'edit_outline':'#38bdf8',
        'edit_bar':'#0f172a','edit_bar_text':'#38bdf8',
    },
}

# ─────────────────────────────────────────────────────────────────────────────
#  Generador principal
# ─────────────────────────────────────────────────────────────────────────────

class PortfolioGenerator:
    def __init__(self, data: dict):
        self.data = data
        self.t = THEMES.get(data.get('plantilla','clasica'), THEMES['clasica'])
        self.año = data.get('año', 1)
        self.nombre = data.get('nombre', 'Estudiante')
        self.semestre = data.get('semestre', 1)

    def generate(self) -> str:
        secciones_body = (
            self._section_inicio() +
            self._section_autobiografia() +
            ''.join(self._section_aplicacion(i) + self._section_integracion(i)
                    for i in range(1, self.año + 1)) +
            self._section_cosmovision()
        )
        return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Portafolio – {self.nombre}</title>
<style>{self._css()}</style>
</head>
<body>

<!-- Barra de edición (solo visible en modo edición) -->
<div id="editBar" class="edit-bar">
  <span>✏️ Modo Edición activo — haz clic en cualquier texto para modificarlo</span>
  <div class="edit-bar-btns">
    <button class="edit-bar-btn secondary" onclick="salirEdicion()">✔ Terminar edición</button>
    <button class="edit-bar-btn primary"   onclick="descargar()">⬇ Descargar portafolio</button>
  </div>
</div>

{self._nav()}

{secciones_body}

<!-- Botón flotante solo para activar edición -->
<button class="fab-edit" id="btnEditar" onclick="toggleEditar()" title="Editar portafolio">✏️</button>

<script>{self._js()}</script>
</body>
</html>"""

    # ── CSS embebido ─────────────────────────────────────────────────────────

    def _css(self):
        t = self.t
        return f"""
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:{t['font']};background:{t['bg']};color:{t['text']};min-height:100vh}}

/* ── Edit bar ── */
.edit-bar{{
  display:none;position:fixed;top:0;left:0;right:0;z-index:200;
  background:{t['edit_bar']};color:{t['edit_bar_text']};
  padding:.6rem 1.5rem;align-items:center;justify-content:space-between;gap:1rem;
  font-size:.88rem;box-shadow:0 2px 8px rgba(0,0,0,.3);
}}
body.editando .edit-bar{{display:flex}}
body.editando nav{{margin-top:44px}}
.edit-bar-btns{{display:flex;gap:.6rem}}
.edit-bar-btn{{padding:.45rem 1.1rem;border-radius:20px;border:none;cursor:pointer;
  font-size:.83rem;font-weight:600;transition:opacity .2s}}
.edit-bar-btn.secondary{{background:rgba(255,255,255,.2);color:{t['edit_bar_text']}}}
.edit-bar-btn.primary{{background:{t['accent']};color:#fff}}
.edit-bar-btn:hover{{opacity:.82}}

/* ── NAV ── */
nav{{background:{t['nav_bg']};display:flex;align-items:center;padding:0 1.5rem;
     position:sticky;top:0;z-index:100;box-shadow:0 2px 8px rgba(0,0,0,.12)}}
.brand{{font-weight:700;font-size:1rem;color:{t['accent']};padding:1rem 1.2rem 1rem 0;
        margin-right:.8rem;border-right:2px solid {t['card_border']};white-space:nowrap}}
nav a{{color:{t['nav_text']};text-decoration:none;padding:1.1rem .9rem;font-size:.82rem;
       font-weight:600;letter-spacing:.05em;text-transform:uppercase;cursor:pointer;
       border-bottom:3px solid transparent;transition:color .2s,border-color .2s;display:block}}
nav a:hover,nav a.nav-activo{{color:{t['nav_hover']};border-bottom-color:{t['nav_hover']}}}
.dropdown{{position:relative}}
.dropdown-menu{{display:none;position:absolute;top:100%;left:0;background:{t['nav_bg']};
               min-width:180px;box-shadow:0 4px 12px rgba(0,0,0,.2);z-index:200}}
.dropdown:hover .dropdown-menu{{display:block}}
.dropdown-menu a{{border-bottom:1px solid {t['card_border']};padding:.75rem 1rem}}
.dropdown-menu a:last-child{{border:none}}

/* ── Sections ── */
.section{{display:none}}.section.activa{{display:block}}

/* ── INICIO ── */
.hero{{background:{t['hero_bg']};color:{t['hero_text']};overflow:hidden}}
.hero-banner{{width:100%;height:240px;object-fit:cover;display:block}}
.hero-banner-placeholder{{height:240px;display:flex;align-items:center;
  justify-content:center;opacity:.5;background:rgba(0,0,0,.2);gap:.8rem;font-size:.95rem;
  color:{t['hero_text']}}}
.hero-info{{padding:2.2rem 3rem;text-align:center}}
.hero-info h1{{font-size:2.5rem;margin-bottom:.4rem;font-weight:700}}
.hero-info .subtitle{{font-size:1.1rem;opacity:.88;margin-bottom:.8rem}}
.badge{{display:inline-block;background:rgba(255,255,255,.2);padding:.4rem 1.1rem;
        border-radius:20px;font-size:.85rem}}
.welcome-row{{display:flex;align-items:center;gap:2.5rem;max-width:960px;
              margin:2.5rem auto;padding:0 2rem 2.5rem}}
.foto-perfil-wrap{{flex-shrink:0;width:160px;height:160px;border-radius:50%;
  border:4px solid {t['accent']};overflow:hidden;background:{t['card_bg']};
  display:flex;align-items:center;justify-content:center;font-size:3rem}}
.foto-perfil-wrap img{{width:100%;height:100%;object-fit:cover}}
.welcome-text h2{{font-size:1.35rem;color:{t['heading']};margin-bottom:.8rem;
  border-bottom:2px solid {t['accent']};padding-bottom:.4rem}}
.welcome-text p{{line-height:1.85;font-size:.96rem}}

/* ── Section content ── */
.sec-wrap{{max-width:960px;margin:2.5rem auto;padding:0 2rem 3rem}}
.sec-header{{display:flex;align-items:center;justify-content:space-between;
             border-bottom:3px solid {t['accent']};padding-bottom:.5rem;margin-bottom:1.5rem}}
.sec-header h2{{font-size:1.5rem;color:{t['heading']};text-transform:uppercase;letter-spacing:.08em}}
.card{{background:{t['card_bg']};border:1px solid {t['card_border']};border-radius:8px;
       padding:1.4rem;margin-bottom:1rem;line-height:1.85}}
.tags{{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.5rem}}
.tag{{background:{t['tag_bg']};color:{t['tag_text']};padding:.3rem .85rem;
      border-radius:20px;font-size:.82rem;font-weight:600;line-height:1.6}}
/* ── Contenedor ordenable ── */
.section-content{{display:flex;flex-direction:row;flex-wrap:wrap;gap:.8rem;margin-top:.5rem;align-items:flex-start}}
.sortable-item{{position:relative;transition:opacity .15s}}
.card-sortable{{flex:0 0 100%;width:100%}}
.sortable-item.dragging{{opacity:.3}}
.sortable-item.drag-over-top{{border-top:3px solid {t['accent']};padding-top:.3rem}}
.sortable-item.drag-over-bot{{border-bottom:3px solid {t['accent']};padding-bottom:.3rem}}
.sortable-item.drag-over-left{{border-left:3px solid {t['accent']};padding-left:.3rem}}
.sortable-item.drag-over-right{{border-right:3px solid {t['accent']};padding-right:.3rem}}
.drag-handle{{display:none;position:absolute;left:0;top:50%;transform:translateY(-50%);
  cursor:grab;color:{t['accent']};opacity:.65;font-size:1.3rem;user-select:none;
  z-index:5;width:1.6rem;text-align:center;line-height:1}}
.drag-handle:active{{cursor:grabbing}}
body.editando .drag-handle{{display:block}}
body.editando .sortable-item{{padding-left:1.8rem}}
.foto-item{{flex:0 0 auto;align-self:flex-start}}
.foto-img-wrap{{position:relative;display:inline-block}}
.foto-img-wrap img{{max-width:260px;border-radius:8px;border:2px solid {t['card_border']};
  display:block}}
.btn-delete-foto{{display:none;position:absolute;top:-9px;right:-9px;
  background:#e74c3c;color:#fff;border:none;border-radius:50%;
  width:22px;height:22px;cursor:pointer;font-size:13px;font-weight:700;
  align-items:center;justify-content:center;line-height:1;z-index:10;
  box-shadow:0 2px 5px rgba(0,0,0,.3);padding:0}}
body.editando .btn-delete-foto{{display:flex}}

/* ── Edit mode ── */
.btn-agregar-foto{{display:none;align-items:center;gap:.4rem;background:{t['accent']};
  color:#fff;border:none;padding:.45rem 1rem;border-radius:20px;cursor:pointer;
  font-size:.82rem;white-space:nowrap}}
body.editando .btn-agregar-foto{{display:flex}}
body.editando .editable{{outline:2px dashed {t['edit_outline']};padding:.25em .4em;
  border-radius:4px;min-height:1.2em;cursor:text}}
body.editando .editable:focus{{outline-color:{t['accent']};background:rgba(128,128,128,.06)}}
body.editando .foto-perfil-wrap{{cursor:pointer;outline:2px dashed {t['edit_outline']}}}
body.editando .hero-banner-placeholder{{cursor:pointer;outline:2px dashed {t['edit_outline']}}}

/* ── FAB editar ── */
.fab-edit{{position:fixed;bottom:1.8rem;right:1.8rem;width:50px;height:50px;
  border-radius:50%;background:{t['accent']};color:#fff;border:none;font-size:1.2rem;
  cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.3);
  display:flex;align-items:center;justify-content:center;transition:transform .2s;z-index:150}}
.fab-edit:hover{{transform:scale(1.1)}}

/* Ocultar FAB y edición en impresión */
@media print{{.fab-edit,.btn-agregar-foto,.edit-bar{{display:none!important}}}}
"""

    # ── JS embebido ──────────────────────────────────────────────────────────

    def _js(self):
        return r"""
// ── Navegación ────────────────────────────────────────────────────────────────
function mostrarSeccion(id) {
  document.querySelectorAll('.section').forEach(s => s.classList.remove('activa'));
  const el = document.getElementById(id);
  if (el) el.classList.add('activa');
  document.querySelectorAll('nav a[data-sec]').forEach(a =>
    a.classList.toggle('nav-activo', a.dataset.sec === id));
  window.scrollTo({top: 0, behavior: 'smooth'});
}
document.addEventListener('DOMContentLoaded', () => {
  mostrarSeccion('inicio');
  toggleEditar();
});

// ── Edición ───────────────────────────────────────────────────────────────────
let editando = false;

function toggleEditar() {
  editando = true;
  document.body.classList.add('editando');
  document.querySelectorAll('.editable').forEach(el => el.contentEditable = true);
  document.getElementById('btnEditar').style.display = 'none';
  _initDrag();
}

function salirEdicion() {
  editando = false;
  document.body.classList.remove('editando');
  document.querySelectorAll('.editable').forEach(el => el.contentEditable = false);
  document.querySelectorAll('.sortable-item').forEach(el => el.draggable = false);
  document.getElementById('btnEditar').style.display = 'flex';
}

// ── Drag & Drop ───────────────────────────────────────────────────────────────
let _dragSrc = null;

function _clearDragClasses() {
  document.querySelectorAll('.drag-over-top, .drag-over-bot, .drag-over-left, .drag-over-right').forEach(el => {
    el.classList.remove('drag-over-top', 'drag-over-bot', 'drag-over-left', 'drag-over-right');
  });
}

function _bindDragItem(el) {
  el.addEventListener('dragstart', function(e) {
    _dragSrc = this;
    e.dataTransfer.effectAllowed = 'move';
    setTimeout(() => this.classList.add('dragging'), 0);
  });
  el.addEventListener('dragend', function() {
    this.classList.remove('dragging');
    _clearDragClasses();
    _dragSrc = null;
  });
  el.addEventListener('dragover', function(e) {
    e.preventDefault();
    if (!_dragSrc || _dragSrc === this) return;
    _clearDragClasses();
    const rect = this.getBoundingClientRect();
    const srcIsPhoto = _dragSrc.classList.contains('foto-item');
    const tgtIsPhoto = this.classList.contains('foto-item');
    if (srcIsPhoto && tgtIsPhoto) {
      // horizontal placement: left or right of target photo
      const after = e.clientX > rect.left + rect.width / 2;
      if (after) {
        this.classList.add('drag-over-right');
        this.parentNode.insertBefore(_dragSrc, this.nextSibling);
      } else {
        this.classList.add('drag-over-left');
        this.parentNode.insertBefore(_dragSrc, this);
      }
    } else {
      // vertical placement: above or below target
      const after = e.clientY > rect.top + rect.height / 2;
      if (after) {
        this.classList.add('drag-over-bot');
        this.parentNode.insertBefore(_dragSrc, this.nextSibling);
      } else {
        this.classList.add('drag-over-top');
        this.parentNode.insertBefore(_dragSrc, this);
      }
    }
  });
}

function _initDrag() {
  document.querySelectorAll('.sortable-item').forEach(el => {
    el.draggable = true;
    _bindDragItem(el);
  });
}

// ── Eliminar foto ─────────────────────────────────────────────────────────────
function deletePhoto(btn) {
  if (!editando) return;
  const item = btn.closest('.sortable-item');
  if (item) item.remove();
}

// ── Crear elemento foto ────────────────────────────────────────────────────────
function _crearFotoItem(src) {
  const item = document.createElement('div');
  item.className = 'sortable-item foto-item';
  item.draggable = editando;
  const handle = document.createElement('div');
  handle.className = 'drag-handle';
  handle.title = 'Arrastrar';
  handle.textContent = '⠿';
  const wrap = document.createElement('div');
  wrap.className = 'foto-img-wrap';
  const img = document.createElement('img');
  img.src = src;
  img.alt = 'Foto';
  const btn = document.createElement('button');
  btn.className = 'btn-delete-foto';
  btn.title = 'Eliminar foto';
  btn.textContent = '✕';
  btn.setAttribute('onclick', 'deletePhoto(this)');
  wrap.appendChild(img);
  wrap.appendChild(btn);
  item.appendChild(handle);
  item.appendChild(wrap);
  _bindDragItem(item);
  return item;
}

// ── Subir foto de perfil / banner ─────────────────────────────────────────────
function subirFotoPerfil(tipo) {
  if (!editando) return;
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = 'image/*';
  input.onchange = e => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = ev => {
      if (tipo === 'perfil') {
        const wrap = document.getElementById('fotoPerfil');
        wrap.innerHTML = `<img src="${ev.target.result}">`;
      } else {
        const viejo = document.querySelector('.hero-banner, .hero-banner-placeholder');
        if (viejo) {
          const img = document.createElement('img');
          img.className = 'hero-banner';
          img.src = ev.target.result;
          viejo.replaceWith(img);
        }
      }
    };
    reader.readAsDataURL(file);
  };
  input.click();
}

// ── Subir fotos a una sección (como items arrastrables) ────────────────────────
function subirFoto(containerId) {
  if (!editando) return;
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = 'image/*';
  input.multiple = true;
  input.onchange = e => {
    const container = document.getElementById(containerId);
    Array.from(e.target.files).forEach(file => {
      const reader = new FileReader();
      reader.onload = ev => {
        container.appendChild(_crearFotoItem(ev.target.result));
      };
      reader.readAsDataURL(file);
    });
  };
  input.click();
}

// ── Descargar (sin botones de edición) ───────────────────────────────────────
function descargar() {
  salirEdicion();

  setTimeout(() => {
    const clone = document.documentElement.cloneNode(true);

    clone.querySelectorAll(
      '.fab-edit, .edit-bar, .btn-agregar-foto, [id="btnEditar"], .drag-handle, .btn-delete-foto'
    ).forEach(el => el.remove());

    clone.querySelectorAll('[contenteditable]').forEach(el =>
      el.removeAttribute('contenteditable'));
    clone.querySelectorAll('[draggable]').forEach(el =>
      el.removeAttribute('draggable'));
    clone.querySelectorAll('.dragging,.drag-over-top,.drag-over-bot').forEach(el =>
      el.classList.remove('dragging','drag-over-top','drag-over-bot'));
    clone.querySelector('body').classList.remove('editando');

    const html = '<!DOCTYPE html>' + clone.outerHTML;
    const blob = new Blob([html], { type: 'text/html' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'portafolio.html';
    a.click();
  }, 100);
}
"""

    # ── NAV ─────────────────────────────────────────────────────────────────

    def _nav(self):
        items = [
            "<a data-sec='inicio' onclick=\"mostrarSeccion('inicio')\">Inicio</a>",
            "<a data-sec='autobiografia' onclick=\"mostrarSeccion('autobiografia')\">Autobiografía</a>",
        ]
        for i in range(1, self.año + 1):
            r = ['I','II','III'][i-1]
            items.append(f"""<div class="dropdown">
  <a>Competencias {r} ▾</a>
  <div class="dropdown-menu">
    <a data-sec="aplicacion{i}" onclick="mostrarSeccion('aplicacion{i}')">Aplicación {r}</a>
    <a data-sec="integracion{i}" onclick="mostrarSeccion('integracion{i}')">Integración {r}</a>
  </div>
</div>""")
        items.append("<a data-sec='cosmovision' onclick=\"mostrarSeccion('cosmovision')\">Cosmovisión</a>")
        return f'<nav><div class="brand">{self.nombre}</div>{"".join(items)}</nav>'

    # ── INICIO ───────────────────────────────────────────────────────────────

    def _section_inicio(self):
        sem = self.semestre
        sem_txt = SEMESTRES_TEXTO[sem - 1] if 1 <= sem <= 6 else str(sem)
        intro = (
            f'Mi nombre es {self.nombre}, actualmente me encuentro cursando el {sem_txt} semestre '
            f'de la carrera de Ingeniería en Sistemas Computacionales. '
            f'Les doy la más cordial bienvenida a mi portafolio universitario, '
            f'donde podrán conocer mis proyectos, actividades y reflexiones '
            f'a lo largo de mi formación académica.'
        )
        return f"""
<section id="inicio" class="section">
  <div class="hero">
    <div class="hero-banner-placeholder" onclick="subirFotoPerfil('banner')">
      📷 Haz clic aquí para agregar foto de portada (modo edición)
    </div>
    <div class="hero-info">
      <h1 class="editable">{self.nombre}</h1>
      <p class="subtitle">Portafolio Universitario</p>
      <span class="badge">Semestre {sem} &nbsp;·&nbsp; Ingeniería en Sistemas Computacionales</span>
    </div>
  </div>
  <div class="welcome-row">
    <div class="foto-perfil-wrap" id="fotoPerfil" onclick="subirFotoPerfil('perfil')">
      <span title="Clic para cambiar foto">👤</span>
    </div>
    <div class="welcome-text">
      <h2>Bienvenidos a mi portafolio</h2>
      <p class="editable">{intro}</p>
    </div>
  </div>
</section>"""

    # ── Helpers HTML ─────────────────────────────────────────────────────────

    def _foto_item(self, src):
        return (
            '<div class="sortable-item foto-item">'
            '<div class="drag-handle" title="Arrastrar">⠿</div>'
            '<div class="foto-img-wrap">'
            f'<img src="{src}" alt="Foto">'
            '<button class="btn-delete-foto" onclick="deletePhoto(this)" title="Eliminar foto">✕</button>'
            '</div></div>'
        )

    def _card_item(self, inner):
        return (
            '<div class="sortable-item card-sortable">'
            '<div class="drag-handle" title="Arrastrar">⠿</div>'
            f'{inner}'
            '</div>'
        )

    # ── AUTOBIOGRAFÍA ────────────────────────────────────────────────────────

    def _section_autobiografia(self):
        texto = mejorar_autobiografia(self.data.get('autobiografia',''))
        parrafos = [p.strip() for p in texto.split('\n') if p.strip()] or [texto]
        contenido = ''.join(f'<p style="margin-bottom:.9rem">{p}</p>' for p in parrafos)
        fotos = self.data.get('fotos_bio', [])
        items = self._card_item(f'<div class="card editable">{contenido}</div>')
        items += ''.join(self._foto_item(f) for f in fotos)
        return f"""
<section id="autobiografia" class="section">
  <div class="sec-wrap">
    <div class="sec-header">
      <h2>Autobiografía</h2>
      <button class="btn-agregar-foto" onclick="subirFoto('fotos-bio')">📷 Agregar foto</button>
    </div>
    <div class="section-content" id="fotos-bio">{items}</div>
  </div>
</section>"""

    # ── APLICACIÓN ──────────────────────────────────────────────────────────

    def _section_aplicacion(self, num):
        roman = ['I','II','III'][num-1]
        sem_a, sem_b = (num-1)*2+1, num*2
        # Usa clave numerada primero, luego la genérica como fallback
        proyectos = self.data.get(f'proyectos_{num}', self.data.get('proyectos', ''))
        items = [p.strip() for p in re.split(r'[,\n]', proyectos) if p.strip()]
        card_items = ''.join(
            self._card_item(f'<div class="card"><p class="editable">{mejorar_item(it, INTROS_PROYECTO)}</p></div>')
            for it in items
        ) or self._card_item(f'<div class="card editable">{proyectos}</div>')
        fotos = self.data.get(f'fotos_apli_{num}', [])
        foto_items = ''.join(self._foto_item(f) for f in fotos)
        return f"""
<section id="aplicacion{num}" class="section">
  <div class="sec-wrap">
    <div class="sec-header">
      <h2>Aplicación {roman} — Proyectos</h2>
      <button class="btn-agregar-foto" onclick="subirFoto('fotos-apli{num}')">📷 Agregar evidencia</button>
    </div>
    <p style="font-size:.85rem;opacity:.65;margin-bottom:.6rem">Semestre {sem_a} – Semestre {sem_b}</p>
    <div class="section-content" id="fotos-apli{num}">{card_items}{foto_items}</div>
  </div>
</section>"""

    # ── INTEGRACIÓN ─────────────────────────────────────────────────────────

    def _section_integracion(self, num):
        roman = ['I','II','III'][num-1]
        actividades = self.data.get(f'actividades_{num}', self.data.get('actividades', ''))
        items = [a.strip() for a in re.split(r'[,\n]', actividades) if a.strip()]
        fotos = self.data.get(f'fotos_int_{num}', [])
        foto_items = ''.join(self._foto_item(f) for f in fotos)
        if items:
            act_cards = ''.join(
                self._card_item(f'<div class="card"><p class="editable">{mejorar_item(a, INTROS_ACTIVIDAD)}</p></div>')
                for a in items
            )
        else:
            act_cards = self._card_item(f'<div class="card editable">{actividades}</div>')
        return f"""
<section id="integracion{num}" class="section">
  <div class="sec-wrap">
    <div class="sec-header">
      <h2>Integración {roman} — Actividades</h2>
      <button class="btn-agregar-foto" onclick="subirFoto('fotos-int{num}')">📷 Agregar evidencia</button>
    </div>
    <div class="section-content" id="fotos-int{num}">{act_cards}{foto_items}</div>
  </div>
</section>"""

    # ── COSMOVISIÓN ──────────────────────────────────────────────────────────

    def _section_cosmovision(self):
        texto = mejorar_cosmovision(self.data.get('cosmovision',''))
        parrafos = [p.strip() for p in texto.split('\n') if p.strip()] or [texto]
        contenido = ''.join(f'<p style="margin-bottom:.9rem">{p}</p>' for p in parrafos)
        fotos = self.data.get('fotos_cosmos', [])
        card = self._card_item(
            f'<div class="card"><h3 style="font-size:1rem;margin-bottom:.9rem;color:{self.t["accent"]}">REFLEXIÓN:</h3>'
            f'<div class="editable">{contenido}</div></div>'
        )
        foto_items = ''.join(self._foto_item(f) for f in fotos)
        return f"""
<section id="cosmovision" class="section">
  <div class="sec-wrap">
    <div class="sec-header">
      <h2>Cosmovisión</h2>
      <button class="btn-agregar-foto" onclick="subirFoto('fotos-cosmos')">📷 Agregar foto</button>
    </div>
    <div class="section-content" id="fotos-cosmos">{card}{foto_items}</div>
  </div>
</section>"""
