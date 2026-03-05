"""
main.py - Entry point cua ung dung.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from prometheus_client import make_asgi_app

from src.core.config import get_settings
from src.core.dependencies import close_connections, get_db
from src.core.logger import setup_logging, get_logger
from src.api.routes import chat, healthy
from src.api.middleware.logging import LoggingMiddleware
from src.repositories.message_repo import MessageRepository

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("app_starting", env=settings.app_env, version=settings.app_version)
    yield
    await close_connections()
    logger.info("app_stopped")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middleware ─────────────────────────────────────────────────────────
app.add_middleware(LoggingMiddleware)

# ── Routes ─────────────────────────────────────────────────────────────
app.include_router(healthy.router)
app.include_router(chat.router, prefix="/api/v1")

# ── Prometheus metrics endpoint ────────────────────────────────────────
app.mount("/metrics", make_asgi_app())


# ── Chatbot UI ─────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def ui():
    return """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <title>Chatbot Agent</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap');
    :root {
      --bg: #0a0a0f; --surface: #13131a; --border: #1e1e2e;
      --accent: #00d4ff; --accent2: #7c3aed; --text: #e2e8f0;
      --muted: #4a5568; --success: #10b981; --error: #ef4444;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--text); font-family: 'IBM Plex Sans', sans-serif; height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    .app { width: 100%; max-width: 780px; height: 96vh; display: flex; flex-direction: column; gap: 0; border: 1px solid var(--border); border-radius: 16px; overflow: hidden; background: var(--surface); }
    .header { padding: 14px 20px; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; background: var(--bg); }
    .title { font-family: 'IBM Plex Mono', monospace; font-size: 0.9rem; color: var(--accent); letter-spacing: 0.05em; }
    .links a { font-size: 0.75rem; color: var(--muted); text-decoration: none; margin-left: 14px; transition: color 0.2s; }
    .links a:hover { color: var(--accent); }
    #box { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 14px; scroll-behavior: smooth; }
    #box::-webkit-scrollbar { width: 4px; }
    #box::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
    .msg { max-width: 78%; display: flex; flex-direction: column; gap: 4px; }
    .msg.user { align-self: flex-end; align-items: flex-end; }
    .msg.bot  { align-self: flex-start; align-items: flex-start; }
    .bubble { padding: 10px 14px; border-radius: 12px; line-height: 1.6; font-size: 0.9rem; }
    .user .bubble { background: var(--accent2); color: #fff; border-bottom-right-radius: 4px; }
    .bot  .bubble { background: var(--border); border-bottom-left-radius: 4px; }
    .meta { font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; color: var(--muted); }
    .tools { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 4px; }
    .tool-tag { font-size: 0.7rem; font-family: 'IBM Plex Mono', monospace; background: rgba(0,212,255,0.1); color: var(--accent); border: 1px solid rgba(0,212,255,0.2); padding: 2px 8px; border-radius: 20px; }
    .footer { padding: 14px 16px; border-top: 1px solid var(--border); display: flex; gap: 10px; background: var(--bg); }
    #inp { flex: 1; background: var(--surface); border: 1px solid var(--border); color: var(--text); border-radius: 10px; padding: 11px 16px; font-size: 0.9rem; font-family: 'IBM Plex Sans', sans-serif; outline: none; transition: border-color 0.2s; }
    #inp:focus { border-color: var(--accent); }
    #btn { background: var(--accent); color: #000; border: none; border-radius: 10px; padding: 11px 20px; font-weight: 600; font-size: 0.85rem; cursor: pointer; transition: opacity 0.2s; font-family: 'IBM Plex Mono', monospace; }
    #btn:hover { opacity: 0.85; }
    #btn:disabled { background: var(--muted); cursor: not-allowed; }
    .typing { display: flex; gap: 5px; align-items: center; padding: 12px 14px; }
    .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--muted); animation: pulse 1.2s infinite; }
    .dot:nth-child(2) { animation-delay: 0.2s; }
    .dot:nth-child(3) { animation-delay: 0.4s; }
    @keyframes pulse { 0%,80%,100%{opacity:.3} 40%{opacity:1} }
  </style>
</head>
<body>
<div class="app">
  <div class="header">
    <span class="title">CHATBOT_AGENT v0.1</span>
    <div class="links">
      <a href="http://localhost:3000" target="_blank">Langfuse</a>
      <a href="http://localhost:3001" target="_blank">Grafana</a>
      <a href="/docs" target="_blank">API</a>
    </div>
  </div>
  <div id="box">
    <div class="msg bot">
      <div class="bubble">Xin chao! Toi co the giup gi cho ban? Thu hoi ve thoi tiet, tinh toan, hoac xem gio hien tai.</div>
    </div>
  </div>
  <div class="footer">
    <input id="inp" placeholder="Nhap tin nhan..." />
    <button id="btn" onclick="send()">GUI</button>
  </div>
</div>
<script>
  let sessionId = null;

  async function send() {
    const inp = document.getElementById('inp');
    const msg = inp.value.trim();
    if (!msg) return;
    inp.value = '';
    document.getElementById('btn').disabled = true;
    addMsg(msg, 'user');
    const typingEl = addTyping();

    try {
      const res = await fetch('/api/v1/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: msg, session_id: sessionId })
      });
      typingEl.remove();
      if (!res.ok) { addMsg('Loi server.', 'bot'); return; }
      const data = await res.json();
      sessionId = data.session_id;
      addMsg(data.reply, 'bot', data.tool_calls, data.latency_ms, data.usage);
    } catch(e) {
      typingEl.remove();
      addMsg('Loi ket noi.', 'bot');
    }
    document.getElementById('btn').disabled = false;
    inp.focus();
  }

  function addMsg(text, role, toolCalls=[], latency=null, usage=null) {
    const box = document.getElementById('box');
    const wrap = document.createElement('div');
    wrap.className = `msg ${role}`;

    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.textContent = text;
    wrap.appendChild(bubble);

    if (toolCalls?.length) {
      const tools = document.createElement('div');
      tools.className = 'tools';
      toolCalls.forEach(tc => {
        const t = document.createElement('span');
        t.className = 'tool-tag';
        t.textContent = tc.tool;
        tools.appendChild(t);
      });
      wrap.appendChild(tools);
    }

    if (latency) {
      const meta = document.createElement('div');
      meta.className = 'meta';
      meta.textContent = `${latency}ms | ${usage?.total_tokens ?? '-'} tokens | $${usage?.estimated_cost_usd ?? '-'}`;
      wrap.appendChild(meta);
    }

    box.appendChild(wrap);
    box.scrollTop = box.scrollHeight;
    return wrap;
  }

  function addTyping() {
    const box = document.getElementById('box');
    const wrap = document.createElement('div');
    wrap.className = 'msg bot';
    wrap.innerHTML = '<div class="bubble typing"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>';
    box.appendChild(wrap);
    box.scrollTop = box.scrollHeight;
    return wrap;
  }

  document.getElementById('inp').addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
  });
</script>
</body>
</html>"""
