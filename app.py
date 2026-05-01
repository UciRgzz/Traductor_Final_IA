import re
import uuid
import json
import os
from flask import Flask, request, jsonify, render_template
from chatbot import Chatbot

app = Flask(__name__)

sessions   = {}
portfolios = {}

# ─────────────────────────────────────────────────────────────────────────────
#  Persistencia de sesiones en disco (sobrevive reinicios del servidor)
# ─────────────────────────────────────────────────────────────────────────────

SESSION_STORE = os.path.join(os.path.dirname(__file__), 'sessions_data.json')

def _load_store() -> dict:
    if os.path.exists(SESSION_STORE):
        try:
            with open(SESSION_STORE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def _save_session(session_id: str, bot: 'Chatbot'):
    try:
        store = _load_store()
        store[session_id] = {'state': bot.state, 'data': bot.data}
        with open(SESSION_STORE, 'w', encoding='utf-8') as f:
            json.dump(store, f, ensure_ascii=False)
    except Exception:
        pass

def _restore_session(session_id: str) -> 'Chatbot':
    store = _load_store()
    if session_id in store:
        bot = Chatbot()
        bot.state = store[session_id].get('state', 'INICIO')
        bot.data  = store[session_id].get('data', {})
        return bot
    return Chatbot()

# ─────────────────────────────────────────────────────────────────────────────
#  Parser de portafolios HTML existentes
# ─────────────────────────────────────────────────────────────────────────────

def _txt(html_fragment: str) -> str:
    """Extrae texto plano de HTML."""
    t = re.sub(r'<[^>]+>', ' ', html_fragment)
    t = re.sub(r'\s+', ' ', t)
    return t.strip()

def parse_portfolio_html(html: str) -> dict | None:
    """
    Intenta extraer datos de un portafolio HTML (nuestro formato o el de UMAR).
    Retorna None si el archivo no parece un portafolio.
    """
    hl = html.lower()

    # Verificación básica — debe contener palabras clave de portafolio
    INDICADORES = ['portafolio', 'autobiografía', 'autobiografia',
                   'competencias', 'cosmovisión', 'cosmovision']
    if sum(1 for kw in INDICADORES if kw in hl) < 2:
        return None

    data = {}

    # ── Nombre ──
    for pat in [
        r'<h1[^>]*class=["\'][^"\']*editable[^"\']*["\'][^>]*>([^<]{2,80})</h1>',
        r'<div[^>]*class=["\'][^"\']*brand[^"\']*["\'][^>]*>([^<]{2,80})</div>',
        r'<title>[^-|–]*(.*?)(?:\s*[-|–]|\s*portafolio|</title>)',
        r'<h1[^>]*>([^<]{2,80})</h1>',
    ]:
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            nombre = _txt(m.group(1))
            if 2 < len(nombre) < 80 and 'portafolio' not in nombre.lower():
                data['nombre'] = nombre
                break

    # ── Semestre ──
    m = re.search(r'semestre\s*(\d)\b', hl)
    if m:
        sem = int(m.group(1))
        data['semestre'] = sem
        data['año'] = (sem + 1) // 2

    # ── Autobiografía ──
    for pat in [
        r'id=["\']autobiografia["\'][^>]*>.*?class=["\'][^"\']*editable[^"\']*["\'][^>]*>([\s\S]{20,3000}?)</(?:div|p)>',
        r'(?:autobiografía|autobiografia)\s*<[^>]+>\s*([\s\S]{50,3000}?)(?=<h[1-3]|id=["\'](?:competencias|cosmovision|aplicacion))',
    ]:
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            t = _txt(m.group(1))
            if len(t) > 20:
                data['autobiografia'] = t[:3000]
                break

    # ── Proyectos y actividades por año ──
    for i in range(1, 4):
        r_num = ['I', 'II', 'III'][i - 1]

        # Proyectos (Aplicación)
        for pat in [
            rf'id=["\']aplicacion{i}["\'][^>]*>([\s\S]{{50,3000}}?)(?=id=["\'](?:aplicacion|integracion|cosmovision))',
            rf'aplicaci[oó]n\s+{r_num}\b[^<]*([\s\S]{{30,2000}}?)(?=integrac|aplicaci|cosmovis|</section)',
        ]:
            m = re.search(pat, html, re.IGNORECASE)
            if m:
                t = _txt(m.group(1))
                # Filtrar texto de interfaz
                t = re.sub(r'(Semestre\s+\d\s*[–-]\s*Semestre\s+\d|Agregar evidencia|📷)', '', t)
                t = re.sub(r'\s+', ' ', t).strip()
                if len(t) > 10:
                    data[f'proyectos_{i}'] = t[:2000]
                    break

        # Actividades (Integración)
        for pat in [
            rf'id=["\']integracion{i}["\'][^>]*>([\s\S]{{30,3000}}?)(?=id=["\'](?:aplicacion|integracion|cosmovision))',
            rf'integraci[oó]n\s+{r_num}\b[^<]*([\s\S]{{30,2000}}?)(?=integrac|aplicaci|cosmovis|</section)',
        ]:
            m = re.search(pat, html, re.IGNORECASE)
            if m:
                t = _txt(m.group(1))
                t = re.sub(r'(Agregar evidencia|📷|Actividades realizadas)', '', t)
                t = re.sub(r'\s+', ' ', t).strip()
                if len(t) > 5:
                    data[f'actividades_{i}'] = t[:2000]
                    break

    # ── Cosmovisión ──
    for pat in [
        r'id=["\']cosmovision["\'][^>]*>[\s\S]*?<div[^>]*class=["\'][^"\']*editable[^"\']*["\'][^>]*>([\s\S]{20,3000}?)</div>',
        r'cosmovis[ió]n[\s\S]{0,100}(?:reflexi[oó]n|REFLEXIÓN)[^<]*([\s\S]{50,3000}?)(?=<[hH][1-3]|</section|$)',
    ]:
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            t = _txt(m.group(1))
            if len(t) > 20:
                data['cosmovision'] = t[:3000]
                break

    return data


# ─────────────────────────────────────────────────────────────────────────────
#  Rutas
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    data       = request.json
    session_id = data.get('session_id', 'default')
    user_msg   = data.get('message', '').strip()

    if session_id not in sessions:
        sessions[session_id] = _restore_session(session_id)

    bot      = sessions[session_id]
    response = bot.process(user_msg)

    result = {
        'message':      response['message'],
        'state':        bot.state,
        'done':         response.get('done', False),
        'options':      response.get('options', []),
        'photo_upload': response.get('photo_upload'),
        'meta': {
            'nombre':   bot.data.get('nombre', ''),
            'semestre': bot.data.get('semestre', ''),
        }
    }

    _save_session(session_id, bot)

    if response.get('done'):
        html_port    = bot.generate_portfolio()
        portfolio_id = str(uuid.uuid4())
        portfolios[portfolio_id] = html_port
        result['portfolio_url'] = f'/portfolio/{portfolio_id}'

    return jsonify(result)


@app.route('/upload', methods=['POST'])
def upload():
    session_id = request.form.get('session_id', 'default')
    file = request.files.get('file')

    if not file:
        return jsonify({'valid': False, 'message': 'No se recibió ningún archivo.'}), 400

    try:
        html_content = file.read().decode('utf-8', errors='ignore')
    except Exception:
        return jsonify({'valid': False, 'message': 'No se pudo leer el archivo.'}), 400

    detected = parse_portfolio_html(html_content)

    if not detected:
        return jsonify({
            'valid': False,
            'message': (
                '⚠️ El archivo que subiste **no parece ser un portafolio universitario**.\n\n'
                'Asegúrate de subir el HTML de tu portafolio anterior.\n'
                'Si quieres empezar desde cero, escribe *"crear portafolio"*.'
            )
        })

    if session_id not in sessions:
        sessions[session_id] = _restore_session(session_id)

    bot = sessions[session_id]
    preload = bot.preload_from_upload(detected)
    _save_session(session_id, bot)

    return jsonify({
        'valid':        True,
        'state':        bot.state,
        'message':      preload['message'],
        'options':      preload.get('options', []),
        'photo_upload': preload.get('photo_upload'),
        'meta': {
            'nombre':   bot.data.get('nombre', ''),
            'semestre': bot.data.get('semestre', ''),
        }
    })


@app.route('/upload_images', methods=['POST'])
def upload_images():
    data       = request.get_json()
    session_id = data.get('session_id', 'default')
    field      = data.get('field')
    images     = data.get('images', [])   # lista de data-URL base64

    if session_id not in sessions:
        sessions[session_id] = _restore_session(session_id)

    bot = sessions[session_id]
    bot.data[field] = images
    bot._advance()
    next_q = bot._next_question()

    _save_session(session_id, bot)

    result = {
        'message':      next_q['message'],
        'state':        bot.state,
        'done':         next_q.get('done', False),
        'options':      next_q.get('options', []),
        'photo_upload': next_q.get('photo_upload'),
        'meta': {
            'nombre':   bot.data.get('nombre', ''),
            'semestre': bot.data.get('semestre', ''),
        }
    }

    if next_q.get('done'):
        html_port    = bot.generate_portfolio()
        portfolio_id = str(uuid.uuid4())
        portfolios[portfolio_id] = html_port
        result['portfolio_url'] = f'/portfolio/{portfolio_id}'

    return jsonify(result)


@app.route('/portfolio/<portfolio_id>')
def portfolio(portfolio_id):
    if portfolio_id in portfolios:
        return portfolios[portfolio_id]
    return 'Portafolio no encontrado', 404


@app.route('/reset', methods=['POST'])
def reset():
    data       = request.json
    session_id = data.get('session_id', 'default')
    if session_id in sessions:
        del sessions[session_id]
    try:
        store = _load_store()
        if session_id in store:
            del store[session_id]
            with open(SESSION_STORE, 'w', encoding='utf-8') as f:
                json.dump(store, f, ensure_ascii=False)
    except Exception:
        pass
    return jsonify({'ok': True})


if __name__ == '__main__':
    # use_reloader=False evita que watchdog reinicie el servidor por cambios
    # en librerías del sistema (p.ej. tkinter) que no son de este proyecto.
    app.run(debug=True, use_reloader=False)
    