// ─────────────────────────────────────────────────────────────────────────────
//  chat.js - CORREGIDO CON AUTO-SCROLL MEJORADO
// ─────────────────────────────────────────────────────────────────────────────

const SESSION_KEY = 'portafolio_session';
const HISTORY_KEY = 'portafolio_history';

let sessionId = sessionStorage.getItem(SESSION_KEY);
if (!sessionId) { sessionId = newSessionId(); sessionStorage.setItem(SESSION_KEY, sessionId); }

let currentMeta = { nombre: '', semestre: '' };

// ── DOM refs ──────────────────────────────────────────────────────────────────
const chatBox    = document.getElementById('chatBox');
const userInput  = document.getElementById('userInput');
const btnSend    = document.getElementById('btnSend');
const optionsBar = document.getElementById('optionsBar');
const btnReset   = document.getElementById('btnReset');
const historyList  = document.getElementById('historyList');
const historyEmpty = document.getElementById('historyEmpty');

let isWaiting  = false;
let autoScroll = true;
let isProgrammaticScroll = false;

// Estado de subida de fotos
let pendingPhotos     = [];
let pendingPhotoField = null;

// ── Scroll ────────────────────────────────────────────────────────────────────
function scrollBottom() {
  if (!autoScroll) return;
  isProgrammaticScroll = true;
  chatBox.scrollTop = chatBox.scrollHeight;
  requestAnimationFrame(() => { isProgrammaticScroll = false; });
}

// Solo detener auto-scroll si es el usuario quien sube manualmente
chatBox.addEventListener('scroll', () => {
  if (isProgrammaticScroll) return;
  const distanciaAlFondo = chatBox.scrollHeight - chatBox.scrollTop - chatBox.clientHeight;
  autoScroll = distanciaAlFondo < 60;
}, { passive: true });

// Al enviar un mensaje: forzar scroll al fondo
function resetUserScroll() {
  autoScroll = true;
  scrollBottom();
}

// ── Dark mode premium + efectos IA ────────────────────────────────────────────
const themeToggle = document.getElementById('themeToggle');
if (themeToggle) {
  const savedTheme = localStorage.getItem('theme') || 'dark';
  document.documentElement.setAttribute('data-theme', savedTheme);
  themeToggle.textContent = savedTheme === 'dark' ? '☀️' : '🌙';
  
  themeToggle.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    themeToggle.textContent = newTheme === 'dark' ? '☀️' : '🌙';
    
    document.body.style.transition = 'background 0.3s ease';
    setTimeout(() => {
      document.body.style.transition = '';
    }, 300);
  });
}

// ── Efecto de onda al hacer clic ──────────────────────────────────────────────
function createRipple(event) {
  const ripple = document.createElement('div');
  ripple.className = 'ai-ripple';
  ripple.style.left = event.clientX - 50 + 'px';
  ripple.style.top = event.clientY - 50 + 'px';
  document.body.appendChild(ripple);
  
  setTimeout(() => {
    ripple.remove();
  }, 600);
}

document.addEventListener('click', (e) => {
  if (e.target.closest('.btn-send') || e.target.closest('.opt-btn')) {
    createRipple(e);
  }
});

// ── Auto-expand textarea ──────────────────────────────────────────────────────
const textarea = document.getElementById('userInput');
if (textarea) {
  textarea.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 120) + 'px';
  });
}

// ── Cerrar sidebar en móvil ───────────────────────────────────────────────────
document.addEventListener('click', (e) => {
  const sidebar = document.getElementById('sidebar');
  if (window.innerWidth <= 768 && sidebar && sidebar.classList.contains('open')) {
    if (!sidebar.contains(e.target) && !e.target.closest('.btn-new-chat')) {
      sidebar.classList.remove('open');
    }
  }
});

// ── Init ──────────────────────────────────────────────────────────────────────
window.addEventListener('DOMContentLoaded', () => {
  renderHistory();
  addBotMessage(
    'Hola 👋 Soy tu asistente de portafolios universitarios.\n' +
    'Puedo generar tu portafolio automáticamente.\n\n' +
    'Escribe *"quiero crear mi portafolio"* para comenzar.'
  );
  userInput.focus();
});

// ── Eventos ───────────────────────────────────────────────────────────────────
btnSend.addEventListener('click', () => sendMessage());
userInput.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { 
    e.preventDefault(); 
    sendMessage();
  }
});
btnReset.addEventListener('click', resetConversation);
document.getElementById('fileInput').addEventListener('change', handleFileUpload);

// ── Enviar mensaje ────────────────────────────────────────────────────────────
async function sendMessage(text) {
  const msg = (text ?? userInput.value).trim();
  if (!msg || isWaiting) return;

  addUserMessage(msg);
  if (!text) userInput.value = '';
  clearOptions();
  isWaiting = true;
  
  // Resetear altura del textarea
  if (textarea) {
    textarea.style.height = 'auto';
  }

  const typingEl = addTypingIndicator();
  
  // Resetear userScrolled al enviar un mensaje nuevo
  resetUserScroll();

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId, message: msg })
    });
    const data = await res.json();

    typingEl.remove();
    isWaiting = false;

    if (data.meta) {
      if (data.meta.nombre)   currentMeta.nombre   = data.meta.nombre;
      if (data.meta.semestre) currentMeta.semestre = data.meta.semestre;
    }

    await addBotMessage(data.message);

    if (data.photo_upload) {
      renderPhotoUpload(data.photo_upload);
    } else if (data.options && data.options.length) {
      renderOptions(data.options);
    }

    if (data.done && data.portfolio_url) {
      addPortfolioLink(data.portfolio_url);
      saveToHistory(data.portfolio_url);
    }
  } catch (err) {
    typingEl.remove();
    isWaiting = false;
    addBotMessage('⚠️ Hubo un error de conexión. Intenta de nuevo.', true);
    console.error(err);
  }
}

// ── Mensajes mejorados con scroll automático ──────────────────────────────────

function addBotMessage(rawText, instant = false) {
  return new Promise(resolve => {
    const el = document.createElement('div');
    el.className = 'msg bot';
    el.innerHTML = `<div class="avatar">🤖</div><div class="bubble"></div>`;
    chatBox.appendChild(el);
    autoScroll = true;
    scrollBottom();

    const bubble = el.querySelector('.bubble');

    if (instant || rawText.length < 20) {
      bubble.innerHTML = formatText(rawText);
      resolve();
      return;
    }

    const words = rawText.split(/(\s+)/);
    const delay = Math.max(18, Math.min(55, 2800 / words.length));

    let i = 0;
    let acc = '';

    function typeNext() {
      if (i < words.length) {
        acc += words[i];
        bubble.innerHTML = formatText(acc) + '<span class="typing-cursor"></span>';
        i++;
        scrollBottom();  // respeta userScrolled: si el usuario subió, no arrastra
        setTimeout(typeNext, words[i - 1].trim() === '' ? 0 : delay);
      } else {
        bubble.innerHTML = formatText(rawText);
        scrollBottom();
        resolve();
      }
    }

    typeNext();
  });
}

function addUserMessage(text) {
  const el = document.createElement('div');
  el.className = 'msg user';
  el.innerHTML = `<div class="avatar">👤</div><div class="bubble">${escapeHtml(text)}</div>`;
  chatBox.appendChild(el);
  scrollBottom();
}

function addTypingIndicator() {
  const el = document.createElement('div');
  el.className = 'msg bot typing';
  el.innerHTML = `<div class="avatar">🤖</div>
    <div class="bubble">
      <span class="dot"></span><span class="dot"></span><span class="dot"></span>
    </div>`;
  chatBox.appendChild(el);
  scrollBottom();
  return el;
}

function addPortfolioLink(url) {
  const bubble = chatBox.querySelector('.msg.bot:last-child .bubble');
  if (!bubble) return;
  const link = document.createElement('a');
  link.href = url;
  link.target = '_blank';
  link.className = 'portfolio-link';
  link.textContent = '🎓 Ver mi portafolio';
  bubble.appendChild(document.createElement('br'));
  bubble.appendChild(link);
  scrollBottom();
}

// ── Opciones rápidas ──────────────────────────────────────────────────────────
function renderOptions(options) {
  optionsBar.innerHTML = '';
  options.forEach(opt => {
    const btn = document.createElement('button');
    btn.className = 'opt-btn';
    btn.textContent = opt;
    btn.addEventListener('click', () => sendMessage(opt));
    optionsBar.appendChild(btn);
  });
}

function clearOptions() { optionsBar.innerHTML = ''; }

// ── Historial ─────────────────────────────────────────────────────────────────
function loadHistory() {
  try { return JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]'); } catch { return []; }
}

function saveHistory(list) { localStorage.setItem(HISTORY_KEY, JSON.stringify(list)); }

function saveToHistory(portfolioUrl) {
  const history = loadHistory();
  const nombre   = currentMeta.nombre   || 'Sin nombre';
  const semestre = currentMeta.semestre ? `· Sem. ${currentMeta.semestre}` : '';
  const entry = { 
    id: sessionId, 
    title: `${nombre} ${semestre}`.trim(),
    date: formatDate(new Date()), 
    portfolioUrl 
  };
  const idx = history.findIndex(h => h.id === sessionId);
  if (idx >= 0) history[idx] = entry; 
  else history.unshift(entry);
  saveHistory(history.slice(0, 30));
  renderHistory();
}

function renderHistory() {
  const history = loadHistory();
  historyList.innerHTML = '';
  if (!history.length) { 
    historyEmpty.classList.add('show'); 
    return; 
  }
  historyEmpty.classList.remove('show');
  history.forEach(entry => {
    const item = document.createElement('div');
    item.className = 'history-item' + (entry.id === sessionId ? ' active' : '');
    item.innerHTML = `
      <span class="history-item-title">${escapeHtml(entry.title)}</span>
      <span class="history-item-date">${escapeHtml(entry.date)}</span>
      ${entry.portfolioUrl
        ? `<a class="history-item-link" href="${entry.portfolioUrl}" target="_blank">Ver portafolio →</a>` : ''}`;
    historyList.appendChild(item);
  });
}

// ── Subida de fotos durante la conversación ───────────────────────────────────
function renderPhotoUpload(field) {
  pendingPhotoField = field;
  pendingPhotos     = [];
  optionsBar.innerHTML = '';

  const bar = document.createElement('div');
  bar.className = 'photo-upload-bar';
  bar.id = 'photoUploadBar';
  bar.innerHTML = `
    <div class="photo-previews" id="photoPreviews"></div>
    <div class="photo-actions">
      <label class="btn-add-photo" title="Seleccionar imágenes">
        📷 Agregar fotos
        <input type="file" id="photoFileInput" accept="image/*" multiple hidden>
      </label>
      <button class="btn-send-photos" onclick="submitPhotos()">✅ Listo</button>
      <button class="btn-skip-photos" onclick="sendMessage('Omitir')">Omitir</button>
    </div>`;
  optionsBar.appendChild(bar);

  document.getElementById('photoFileInput').addEventListener('change', handlePhotoSelect);
  scrollBottom();
}

function handlePhotoSelect(e) {
  Array.from(e.target.files).forEach(file => {
    const reader = new FileReader();
    reader.onload = ev => {
      pendingPhotos.push(ev.target.result);
      const previews = document.getElementById('photoPreviews');
      if (previews) {
        const img = document.createElement('img');
        img.src = ev.target.result;
        img.className = 'photo-preview-thumb';
        previews.appendChild(img);
        scrollBottom();
      }
    };
    reader.readAsDataURL(file);
  });
  e.target.value = '';
}

async function submitPhotos() {
  clearOptions();
  isWaiting = true;

  const count = pendingPhotos.length;
  addUserMessage(count > 0 ? `📷 ${count} foto(s) subida(s)` : 'Sin fotos');
  const typingEl = addTypingIndicator();
  resetUserScroll();

  const field  = pendingPhotoField;
  const images = [...pendingPhotos];
  pendingPhotos     = [];
  pendingPhotoField = null;

  try {
    const res = await fetch('/upload_images', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId, field, images })
    });
    const data = await res.json();

    typingEl.remove();
    isWaiting = false;

    if (data.meta) {
      if (data.meta.nombre)   currentMeta.nombre   = data.meta.nombre;
      if (data.meta.semestre) currentMeta.semestre = data.meta.semestre;
    }

    await addBotMessage(data.message);

    if (data.photo_upload) {
      renderPhotoUpload(data.photo_upload);
    } else if (data.options && data.options.length) {
      renderOptions(data.options);
    }

    if (data.done && data.portfolio_url) {
      addPortfolioLink(data.portfolio_url);
      saveToHistory(data.portfolio_url);
    }
  } catch (err) {
    typingEl.remove();
    isWaiting = false;
    addBotMessage('⚠️ Error al subir fotos. Intenta de nuevo.', true);
    console.error(err);
  }
}

// ── Upload de portafolio existente ────────────────────────────────────────────
async function handleFileUpload(e) {
  const file = e.target.files[0];
  if (!file) return;

  e.target.value = '';

  if (!file.name.endsWith('.html') && file.type !== 'text/html') {
    addBotMessage('⚠️ Por favor sube un archivo HTML (.html)', true);
    return;
  }

  isWaiting = true;
  addUserMessage(`📎 ${file.name}`);
  const typingEl = addTypingIndicator();

  const formData = new FormData();
  formData.append('file', file);
  formData.append('session_id', sessionId);

  try {
    const res = await fetch('/upload', { method: 'POST', body: formData });
    const data = await res.json();

    typingEl.remove();
    isWaiting = false;

    await addBotMessage(data.message);

    if (data.valid && data.meta) {
      if (data.meta.nombre)   currentMeta.nombre   = data.meta.nombre;
      if (data.meta.semestre) currentMeta.semestre = data.meta.semestre;
    }

    if (data.photo_upload) {
      renderPhotoUpload(data.photo_upload);
    } else if (data.options && data.options.length) {
      renderOptions(data.options);
    }

  } catch (err) {
    typingEl.remove();
    isWaiting = false;
    addBotMessage('⚠️ Error al procesar el archivo. Intenta de nuevo.', true);
    console.error(err);
  }
}

// ── Reset ─────────────────────────────────────────────────────────────────────
async function resetConversation() {
  await fetch('/reset', {
    method: 'POST', 
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId })
  });
  sessionId = newSessionId();
  sessionStorage.setItem(SESSION_KEY, sessionId);
  currentMeta = { nombre: '', semestre: '' };
  chatBox.innerHTML = '';
  clearOptions();
  renderHistory();
  autoScroll = true;
  addBotMessage('Nueva conversación iniciada 🔄\n\nEscribe *"quiero crear mi portafolio"* para comenzar.');
  userInput.focus();
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function newSessionId() { return 'sess_' + Math.random().toString(36).slice(2, 11); }

function resetUserScroll() {
  autoScroll = true;
  scrollBottom();
}

function escapeHtml(str) {
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function formatText(str) {
  return escapeHtml(str)
    .replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>')
    .replace(/\*(.+?)\*/g,'<strong>$1</strong>')
    .replace(/\n/g,'<br>');
}

function formatDate(d) {
  return d.toLocaleDateString('es-MX',{day:'2-digit',month:'short',year:'numeric'});
}