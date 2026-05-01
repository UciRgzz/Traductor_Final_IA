import re
from generator import PortfolioGenerator

# ─────────────────────────────────────────────────────────────────────────────
#  Máquina de estados dinámica
# ─────────────────────────────────────────────────────────────────────────────

PLANTILLAS = {'1': 'clasica', '2': 'moderna', '3': 'minimalista'}

KEYWORDS_INICIO = [
    'portafolio', 'crear', 'crea', 'genera', 'hacer',
    'quiero', 'haz', 'necesito', 'nuevo',
]

PREGUNTAS = {
    'AUTOBIOGRAFIA': (
        'Cuéntame sobre ti para tu **Autobiografía**\n'
        '(quién eres, de dónde vienes, tus intereses y metas):'
    ),
    'PROYECTOS_1': (
        '¿Qué **proyectos** desarrollaste durante tu **primer año**? '
        '(Aplicación I · Semestres 1 y 2)\n'
        'Puedes listarlos separados por comas.'
    ),
    'ACTIVIDADES_1': (
        '¿Qué **actividades** realizaste durante tu **primer año**? '
        '(Integración I)\n'
        'Eventos, talleres, convivencias, servicio social, etc.'
    ),
    'PROYECTOS_2': (
        '¡Excelente! Ahora cuéntame los **proyectos de segundo año** '
        '(Aplicación II · Semestres 3 y 4)\n'
        '¿Qué desarrollaste en este período?'
    ),
    'ACTIVIDADES_2': (
        '¿Qué **actividades** realizaste durante tu **segundo año**? '
        '(Integración II)\n'
        'Actividades académicas, extracurriculares, viajes escolares, etc.'
    ),
    'PROYECTOS_3': (
        'Ahora los **proyectos de tercer año** '
        '(Aplicación III · Semestres 5 y 6)\n'
        '¿Cuáles fueron tus proyectos más recientes?'
    ),
    'ACTIVIDADES_3': (
        '¿Qué **actividades** realizaste en tu **tercer año**? '
        '(Integración III)\n'
        'Incluye eventos, prácticas, proyectos sociales, etc.'
    ),
    'COSMOVISION': (
        'Ya casi terminamos 🎉 Escribe tu **reflexión personal** sobre tu experiencia universitaria.\n'
        '(Esto irá en tu Cosmovisión)'
    ),
}

ROMAN = ['I', 'II', 'III']
SEM_TXT = ['primero', 'segundo', 'tercero', 'cuarto', 'quinto', 'sexto']

_PALABRAS_OMITIR = (
    'omitir', 'no', 'saltar', 'skip', 'siguiente',
    'continuar', 'listo', 'ya', 'pasar', 'sin fotos',
)


class Chatbot:
    def __init__(self):
        self.state = 'INICIO'
        self.data = {}

    # ── Flujo dinámico ────────────────────────────────────────────────────────

    @property
    def flow(self):
        año = self.data.get('año', 1)
        steps = ['INICIO', 'NOMBRE', 'SEMESTRE', 'AUTOBIOGRAFIA', 'FOTOS_BIO']
        for i in range(1, año + 1):
            steps += [f'PROYECTOS_{i}', f'FOTOS_APLI_{i}', f'ACTIVIDADES_{i}', f'FOTOS_INT_{i}']
        steps += ['COSMOVISION', 'FOTOS_COSMOS', 'PLANTILLA', 'DONE']
        return steps

    def _advance(self):
        """Avanza al siguiente estado, saltando los que ya tienen datos."""
        try:
            idx = self.flow.index(self.state)
            for next_state in self.flow[idx + 1:]:
                field = self._state_to_field(next_state)
                if not field or field not in self.data:
                    self.state = next_state
                    return
            self.state = 'DONE'
        except (ValueError, IndexError):
            self.state = 'DONE'

    def _state_to_field(self, state):
        mapping = {
            'NOMBRE': 'nombre', 'AUTOBIOGRAFIA': 'autobiografia',
            'COSMOVISION': 'cosmovision', 'PLANTILLA': 'plantilla',
            'FOTOS_BIO': 'fotos_bio', 'FOTOS_COSMOS': 'fotos_cosmos',
        }
        if state in mapping:
            return mapping[state]
        m = re.match(r'(PROYECTOS|ACTIVIDADES)_(\d)', state)
        if m:
            prefix = 'proyectos' if m.group(1) == 'PROYECTOS' else 'actividades'
            return f'{prefix}_{m.group(2)}'
        m2 = re.match(r'FOTOS_(APLI|INT)_(\d)', state)
        if m2:
            prefix = 'fotos_apli' if m2.group(1) == 'APLI' else 'fotos_int'
            return f'{prefix}_{m2.group(2)}'
        return None

    # ── Punto de entrada ──────────────────────────────────────────────────────

    def process(self, user_input: str) -> dict:
        text = user_input.strip()
        handlers = {
            'INICIO':        self._handle_inicio,
            'NOMBRE':        self._handle_nombre,
            'SEMESTRE':      self._handle_semestre,
            'AUTOBIOGRAFIA': self._handle_texto('autobiografia'),
            'PROYECTOS_1':   self._handle_texto('proyectos_1'),
            'ACTIVIDADES_1': self._handle_texto('actividades_1'),
            'PROYECTOS_2':   self._handle_texto('proyectos_2'),
            'ACTIVIDADES_2': self._handle_texto('actividades_2'),
            'PROYECTOS_3':   self._handle_texto('proyectos_3'),
            'ACTIVIDADES_3': self._handle_texto('actividades_3'),
            'COSMOVISION':   self._handle_texto('cosmovision', min_len=10),
            'PLANTILLA':     self._handle_plantilla,
            'DONE':          self._handle_done,
            'FOTOS_BIO':     self._handle_fotos('fotos_bio'),
            'FOTOS_COSMOS':  self._handle_fotos('fotos_cosmos'),
            'FOTOS_APLI_1':  self._handle_fotos('fotos_apli_1'),
            'FOTOS_INT_1':   self._handle_fotos('fotos_int_1'),
            'FOTOS_APLI_2':  self._handle_fotos('fotos_apli_2'),
            'FOTOS_INT_2':   self._handle_fotos('fotos_int_2'),
            'FOTOS_APLI_3':  self._handle_fotos('fotos_apli_3'),
            'FOTOS_INT_3':   self._handle_fotos('fotos_int_3'),
        }
        h = handlers.get(self.state)
        return h(text) if h else self._msg('No entendí eso. ¿Puedes intentarlo de nuevo?')

    # ── Handlers ─────────────────────────────────────────────────────────────

    def _handle_inicio(self, text):
        if any(kw in text.lower() for kw in KEYWORDS_INICIO):
            self.state = 'NOMBRE'
            return self._msg(
                '¡Perfecto! Voy a ayudarte a crear tu portafolio universitario.\n\n'
                '¿Cuál es tu **nombre completo**?'
            )
        return self._msg(
            'Hola 👋 Soy tu asistente de portafolios universitarios.\n'
            'Puedo generar tu portafolio automáticamente o completar uno existente.\n\n'
            'Escribe *"quiero crear mi portafolio"* para comenzar,\n'
            'o usa el botón 📎 para subir tu portafolio anterior.'
        )

    def _handle_nombre(self, text):
        if len(text) < 2:
            return self._msg('Por favor escribe tu nombre completo.')
        self.data['nombre'] = text.title()
        self._advance()
        return self._msg(
            f'Mucho gusto, **{self.data["nombre"]}** 😊\n\n'
            '¿En qué **semestre** estás actualmente?',
            options=['1', '2', '3', '4', '5', '6']
        )

    def _handle_semestre(self, text):
        num = text.lower().replace('semestre', '').replace('°', '').strip()
        try:
            sem = int(num)
            if 1 <= sem <= 6:
                self.data['semestre'] = sem
                self.data['año'] = (sem + 1) // 2
                self._advance()
                año = self.data['año']
                comp_label = ' y '.join(ROMAN[:año])
                return self._msg(
                    f'Semestre **{sem}** ✔️ — tu portafolio tendrá Competencias **{comp_label}**.\n\n'
                    + PREGUNTAS['AUTOBIOGRAFIA']
                )
            return self._msg('Por favor escribe un número del 1 al 6.', options=['1','2','3','4','5','6'])
        except ValueError:
            return self._msg('Escribe solo el número de tu semestre.', options=['1','2','3','4','5','6'])

    def _handle_texto(self, field, min_len=3):
        """Fábrica de handlers para campos de texto simples."""
        def handler(text):
            if len(text) < min_len:
                return self._msg(f'Por favor escribe un poco más (mínimo {min_len} caracteres).')
            self.data[field] = text
            self._advance()
            return self._next_question()
        return handler

    def _handle_fotos(self, field):
        """Fábrica de handlers para estados de subida de fotos."""
        def handler(text):
            if text.lower().strip() in _PALABRAS_OMITIR:
                self.data.setdefault(field, [])
                self._advance()
                return self._next_question()
            # Texto no reconocido: volver a mostrar el prompt de fotos
            return self._build_foto_msg(field)
        return handler

    def _build_foto_msg(self, field):
        """Construye el mensaje de solicitud de fotos para un campo dado."""
        if field == 'fotos_bio':
            msg = (
                '📷 Ahora sube las fotos para tu **Autobiografía**.\n'
                'Usa el botón para seleccionar una o varias imágenes, luego presiona **Listo**.\n'
                'O presiona **Omitir** para continuar sin fotos.'
            )
        elif field == 'fotos_cosmos':
            msg = (
                '📷 ¿Tienes fotos para tu **Cosmovisión**?\n'
                'Súbelas con el botón o presiona **Omitir** para continuar.'
            )
        else:
            m = re.match(r'fotos_(apli|int)_(\d)', field)
            if m:
                tipo = 'Aplicación' if m.group(1) == 'apli' else 'Integración'
                roman = ROMAN[int(m.group(2)) - 1]
                msg = (
                    f'📷 Sube las fotos de evidencia para **{tipo} {roman}**.\n'
                    'Puedes subir varias imágenes, o presiona **Omitir** para continuar.'
                )
            else:
                msg = '📷 Sube tus fotos o presiona **Omitir** para continuar.'
        return self._msg(msg, options=['Omitir'], photo_upload=field)

    def _handle_plantilla(self, text):
        key = text.strip().split('.')[0].strip()
        nombre_map = {'clasica': '1', 'clásica': '1', 'moderna': '2', 'minimalista': '3'}
        key = nombre_map.get(key.lower(), key)
        if key in PLANTILLAS:
            self.data['plantilla'] = PLANTILLAS[key]
            self._advance()  # → DONE
            return self._msg(
                f'Plantilla **{self.data["plantilla"].capitalize()}** seleccionada ✨\n'
                'Generando tu portafolio...',
                done=True
            )
        return self._msg(
            'Por favor elige una opción:',
            options=['1. Clásica', '2. Moderna', '3. Minimalista']
        )

    def _handle_done(self, text):
        if any(kw in text.lower() for kw in KEYWORDS_INICIO):
            self.__init__()
            return self._handle_inicio(text)
        return self._msg(
            '¡Tu portafolio ya fue generado! 🎓\n\n'
            'Puedes verlo con el botón verde de arriba.\n'
            'Si quieres crear otro, escribe *"quiero crear mi portafolio"*.'
        )

    # ── Siguiente pregunta dinámica ───────────────────────────────────────────

    def _next_question(self) -> dict:
        """Retorna el mensaje apropiado para el estado actual."""
        if self.state == 'PLANTILLA':
            return self._msg(
                '¡Perfecto! Ya tengo toda la información 🙌\n\n'
                '¿Qué estilo de plantilla prefieres?',
                options=['1. Clásica (azul/beige)', '2. Moderna (oscura)', '3. Minimalista (blanca)']
            )
        if 'FOTOS' in self.state:
            field = self._state_to_field(self.state)
            return self._build_foto_msg(field)
        q = PREGUNTAS.get(self.state)
        if q:
            return self._msg(q)
        return self._msg('Continuemos...')

    # ── Upload de archivo ─────────────────────────────────────────────────────

    def preload_from_upload(self, detected: dict) -> dict:
        """
        Pre-carga datos de un portafolio subido.
        Retorna dict con message, options y photo_upload.
        """
        for k, v in detected.items():
            if k not in self.data:
                self.data[k] = v

        if 'semestre' in self.data and 'año' not in self.data:
            self.data['año'] = (self.data['semestre'] + 1) // 2

        nombre = self.data.get('nombre', 'el portafolio')
        sem    = self.data.get('semestre', '?')
        año    = self.data.get('año', 1)

        encontrado = []
        faltante   = []

        checks = [('autobiografia', 'Autobiografía')]
        for i in range(1, año + 1):
            r = ROMAN[i-1]
            checks += [(f'proyectos_{i}', f'Aplicación {r}'),
                       (f'actividades_{i}', f'Integración {r}')]
        checks.append(('cosmovision', 'Cosmovisión'))

        for field, label in checks:
            if field in self.data:
                encontrado.append(f'✅ {label}')
            else:
                faltante.append(f'❌ {label}')

        self._move_to_first_missing()

        msg = f'📂 Portafolio detectado de **{nombre}** (Semestre {sem})\n\n'
        if encontrado:
            msg += '**Secciones encontradas:**\n' + '\n'.join(encontrado)
        if faltante:
            if encontrado:
                msg += '\n\n'
            msg += '**Secciones faltantes:**\n' + '\n'.join(faltante)
            msg += '\n\nTe haré solo las preguntas necesarias para completar tu portafolio.'
        else:
            msg += '\n\n¡Tu portafolio ya está completo!\nSolo elige la plantilla o sube fotos.'

        result = {'message': msg, 'options': [], 'photo_upload': None}
        if self.state != 'DONE':
            next_q = self._next_question()
            result['message'] += '\n\n' + next_q.get('message', '')
            result['options'] = next_q.get('options', [])
            result['photo_upload'] = next_q.get('photo_upload')
        return result

    def _move_to_first_missing(self):
        """Avanza al primer estado cuyo campo no tiene datos (texto primero, luego fotos)."""
        # Primero buscar estados de texto faltantes
        for state in self.flow:
            if state in ('INICIO', 'DONE') or 'FOTOS' in state:
                continue
            field = self._state_to_field(state)
            if field and field not in self.data:
                self.state = state
                return
        # Todos los textos presentes: ir al primer estado de fotos faltante
        for state in self.flow:
            if 'FOTOS' not in state:
                continue
            field = self._state_to_field(state)
            if field and field not in self.data:
                self.state = state
                return
        self.state = 'PLANTILLA'

    # ── Generación ────────────────────────────────────────────────────────────

    def generate_portfolio(self) -> str:
        return PortfolioGenerator(self.data).generate()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _msg(self, text, options=None, done=False, photo_upload=None):
        r = {'message': text, 'done': done}
        if options:
            r['options'] = options
        if photo_upload:
            r['photo_upload'] = photo_upload
        return r
