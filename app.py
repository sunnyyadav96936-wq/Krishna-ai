import os
import json
import uuid
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

URL = "https://api.sarvam.ai/v1/chat/completions"
HEADERS = {
    "api-subscription-key": os.environ["SARVAM_API_KEY"],
    "Content-Type": "application/json"
}

CHATS_FILE = "chats.json"

def load_chats():
    if os.path.exists(CHATS_FILE):
        try:
            with open(CHATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_chats(chats):
    with open(CHATS_FILE, "w", encoding="utf-8") as f:
        json.dump(chats, f, ensure_ascii=False, indent=2)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Krishna AI</title>
    <link rel="icon" type="image/png" href="/static/logo.png">
    <link rel="apple-touch-icon" href="/static/logo.png">
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', system-ui, sans-serif;
            width: 100%; max-width: 100%; margin: 0; padding: 8px;
            background: radial-gradient(circle at top left, #1e1b4b, #0b0f19 55%, #060913);
            color: #e2e8f0;
            height: 100dvh; display: flex; flex-direction: column;
        }
        /* Glass Header */
        .header {
            display: flex; align-items: center; justify-content: space-between;
            padding: 8px 12px; margin-bottom: 10px;
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 18px; backdrop-filter: blur(12px);
        }
        .header-left { display: flex; align-items: center; gap: 10px; }
        .menu-btn { background: none; border: none; font-size: 22px; cursor: pointer; padding: 4px; color: #c7d2fe; }
        .header img { width: 34px; height: 34px; border-radius: 10px; box-shadow: 0 0 12px rgba(56,189,248,0.55); }
        .model-pill {
            background: rgba(56,189,248,0.12);
            border: 1px solid rgba(56,189,248,0.35);
            border-radius: 18px; padding: 5px 12px;
            font-size: 13px; font-weight: 600; color: #7dd3fc;
            cursor: pointer; display: flex; align-items: center; gap: 4px;
        }
        .new-chat-top {
            background: linear-gradient(135deg, #06b6d4, #8b5cf6);
            color: #fff; border: none; border-radius: 18px;
            padding: 7px 14px; font-size: 13px; font-weight: 600;
            cursor: pointer; box-shadow: 0 0 12px rgba(139,92,246,0.45);
        }

        /* Chat Area */
        #chat-box {
            flex: 1; overflow-y: auto; padding: 12px 6px;
            display: flex; flex-direction: column;
        }
        /* Welcome Screen */
        .welcome {
            margin: auto; text-align: center; padding: 20px 10px; max-width: 90%;
        }
        .welcome img {
            width: 78px; height: 78px; border-radius: 20px;
            box-shadow: 0 0 28px rgba(56,189,248,0.5), 0 0 50px rgba(168,85,247,0.35);
            margin-bottom: 14px;
        }
        .welcome h2 {
            margin: 0 0 6px; font-size: 22px;
            background: linear-gradient(90deg, #38bdf8, #c084fc);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }
        .welcome p { margin: 0 0 18px; font-size: 13px; color: #94a3b8; }
        .chips { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
        .chip {
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.12);
            color: #e2e8f0; border-radius: 14px; padding: 10px 8px;
            font-size: 13px; cursor: pointer; text-align: center;
        }
        .chip:active { background: rgba(56,189,248,0.2); }

        /* Messages */
        .msg {
            margin: 6px 0; padding: 11px 15px; border-radius: 16px;
            max-width: 84%; line-height: 1.5; white-space: pre-wrap; font-size: 15px;
        }
        .user {
            background: linear-gradient(135deg, #2563eb, #7c3aed);
            color: #fff; margin-left: auto; border-bottom-right-radius: 4px;
            box-shadow: 0 4px 14px rgba(124,58,237,0.3);
        }
        .ai {
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.1);
            color: #f1f5f9; margin-right: auto; border-bottom-left-radius: 4px;
        }
        .ai-actions {
            display: flex; justify-content: space-between; align-items: center;
            margin: 2px 0 10px 4px; max-width: 84%;
        }
        .ai-actions button {
            background: none; border: none; font-size: 15px;
            cursor: pointer; padding: 4px 6px; color: #94a3b8;
        }
        .action-left { display: flex; gap: 4px; }

        #mode-bar {
            display: none; font-size: 12px; color: #7dd3fc;
            background: rgba(56,189,248,0.15); border: 1px solid rgba(56,189,248,0.3);
            padding: 6px 12px; border-radius: 12px; margin-bottom: 6px;
            justify-content: space-between; align-items: center;
        }
        #mode-bar button { background: none; border: none; color: #7dd3fc; font-weight: bold; cursor: pointer; }

        /* Floating Input Bar */
        form {
            display: flex; gap: 8px; align-items: center;
            background: rgba(255,255,255,0.07);
            border: 1px solid rgba(255,255,255,0.15);
            padding: 6px 8px; border-radius: 28px;
            backdrop-filter: blur(12px);
        }
        .plus-btn {
            width: 38px; height: 38px; border-radius: 50%; border: none;
            background: rgba(255,255,255,0.1); font-size: 22px; line-height: 1;
            color: #e2e8f0; cursor: pointer; flex-shrink: 0;
        }
        input[type="text"] {
            flex: 1; padding: 9px 6px; border: none; background: transparent;
            color: #fff; font-size: 15px; outline: none;
        }
        input[type="text"]::placeholder { color: #94a3b8; }
        button[type="submit"] {
            padding: 9px 18px; border: none; border-radius: 22px;
            background: linear-gradient(135deg, #06b6d4, #8b5cf6);
            color: white; font-size: 14px; font-weight: 600;
            cursor: pointer; flex-shrink: 0;
        }
        .disclaimer { font-size: 11px; color: #64748b; text-align: center; margin: 7px 0 2px; line-height: 1.35; }

        /* Sidebar History Drawer */
        #sidebar-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.6); z-index: 110; }
        #sidebar {
            position: fixed; top: 0; bottom: 0; left: -100%;
            width: 82%; max-width: 320px; background: #0f172a; color: #e2e8f0;
            border-right: 1px solid rgba(255,255,255,0.1);
            z-index: 111; display: flex; flex-direction: column;
            padding: 16px; transition: left 0.25s ease;
        }
        #sidebar.open { left: 0; }
        .sb-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
        .sb-head h3 { margin: 0; font-size: 18px; color: #7dd3fc; }
        .sb-close { background: none; border: none; font-size: 22px; cursor: pointer; color: #94a3b8; }
        #sb-search {
            width: 100%; padding: 9px 12px; border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.15); background: rgba(255,255,255,0.06);
            color: #fff; font-size: 14px; margin-bottom: 12px; outline: none;
        }
        #history-list { flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 4px; }
        .hist-item {
            display: flex; justify-content: space-between; align-items: center;
            padding: 10px 12px; border-radius: 10px; cursor: pointer; font-size: 14px; color: #cbd5e1;
        }
        .hist-item:hover, .hist-item.active { background: rgba(56,189,248,0.15); color: #7dd3fc; }
        .hist-title { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex: 1; margin-right: 8px; }
        .hist-del { background: none; border: none; color: #64748b; font-size: 14px; cursor: pointer; }
        .sb-footer { padding-top: 12px; border-top: 1px solid rgba(255,255,255,0.1); display: flex; justify-content: flex-end; }
        .sb-new-btn {
            background: linear-gradient(135deg, #06b6d4, #8b5cf6);
            color: white; border: none; border-radius: 22px; padding: 10px 18px; font-size: 14px; font-weight: 600; cursor: pointer;
        }

        /* Bottom Sheets */
        .overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.6); z-index: 99; }
        .bottom-sheet {
            position: fixed; left: 0; right: 0; bottom: -100%;
            max-width: 600px; margin: 0 auto;
            background: #111827; color: #e2e8f0;
            border-top: 1px solid rgba(255,255,255,0.15);
            border-radius: 24px 24px 0 0;
            padding: 18px 18px 28px; z-index: 100;
            transition: bottom 0.25s ease;
        }
        .bottom-sheet.open { bottom: 0; }
        .sheet-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 18px; }
        .grid-btn {
            background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.1);
            border-radius: 18px; padding: 15px 8px;
            display: flex; flex-direction: column; align-items: center; gap: 6px;
            font-size: 13px; color: #e2e8f0; cursor: pointer;
        }
        .grid-btn span.icon { font-size: 22px; }
        .sheet-list { display: flex; flex-direction: column; gap: 6px; }
        .list-btn { display: flex; align-items: center; gap: 14px; background: none; border: none; padding: 12px 8px; border-radius: 12px; text-align: left; cursor: pointer; width: 100%; color: #e2e8f0; }
        .list-btn:active { background: rgba(255,255,255,0.08); }
        .list-btn .icon { font-size: 22px; width: 28px; text-align: center; }
        .list-btn .title { font-size: 15px; font-weight: 600; color: #f8fafc; }
        .list-btn .desc { font-size: 12px; color: #94a3b8; margin-top: 2px; }

        .sel-row { display: flex; align-items: center; gap: 12px; padding: 12px 8px; border-radius: 12px; cursor: pointer; }
        .sel-row:active { background: rgba(255,255,255,0.08); }
        .sel-check { width: 22px; font-size: 18px; font-weight: bold; color: #38bdf8; text-align: center; }
        .sel-text { flex: 1; }
        .sel-title { font-size: 16px; font-weight: 600; color: #f8fafc; display: flex; align-items: center; gap: 8px; }
        .sel-badge { background: rgba(56,189,248,0.2); color: #7dd3fc; font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 10px; }
        .sel-desc { font-size: 13px; color: #94a3b8; margin-top: 2px; }
        .sel-divider { border: none; border-top: 1px solid rgba(255,255,255,0.1); margin: 12px 0; }
        .sel-sec-title { font-size: 15px; font-weight: 600; color: #cbd5e1; padding: 4px 8px 8px; }
    
.sb-menu { padding: 8px 12px; display: flex; flex-direction: column; gap: 4px; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 8px; }
.sb-item { display: flex; align-items: center; gap: 10px; padding: 9px 10px; border-radius: 10px; color: #e2e8f0; font-size: 14px; cursor: pointer; background: transparent; border: none; text-align: left; width: 100%; }
.sb-item:hover { background: rgba(255,255,255,0.1); }
.sb-sec-title { font-size: 11px; color: #94a3b8; padding: 6px 12px 2px; text-transform: uppercase; letter-spacing: 0.5px; }

.kai-modal-bg { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.75); z-index: 200; align-items: center; justify-content: center; }
.kai-modal-bg.open { display: flex; }
.kai-modal { background: #1e293b; color: #f8fafc; width: 90%; max-width: 420px; border-radius: 16px; padding: 18px; max-height: 80vh; overflow-y: auto; border: 1px solid rgba(255,255,255,0.1); }
.kai-modal-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; font-weight: bold; font-size: 16px; }
.kai-modal-close { background: none; border: none; color: #cbd5e1; font-size: 20px; cursor: pointer; }
.kai-img-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.kai-img-card { background: #0f172a; padding: 6px; border-radius: 10px; text-align: center; }
.kai-img-card img { width: 100%; border-radius: 6px; }
.kai-img-card a { display: inline-block; margin-top: 6px; color: #4ade80; font-size: 12px; text-decoration: none; }
.kai-field { margin-bottom: 14px; }
.kai-field label { display: block; font-size: 13px; color: #cbd5e1; margin-bottom: 6px; }
.kai-field select { width: 100%; padding: 10px; border-radius: 10px; background: #0f172a; color: #fff; border: 1px solid #334155; }
.kai-save-btn { width: 100%; padding: 10px; border-radius: 10px; border: none; background: #3b82f6; color: #fff; font-weight: bold; cursor: pointer; }
</style>
</head>
<body>
    <div class="header">
        <div class="header-left">
            <button type="button" class="menu-btn" id="open-sidebar" title="Chat History">☰</button>
            <img src="/static/logo.png" alt="Krishna AI">
            <button type="button" class="model-pill" id="open-model-sheet">
                <span id="current-model-label">ऑटो</span> ▾
            </button>
        </div>
        <button type="button" class="new-chat-top" onclick="startNewChat()">+ Chat</button>
    </div>

    <div id="chat-box"></div>

    <div id="mode-bar">
        <span id="mode-text"></span>
        <button type="button" onclick="clearMode()">✕</button>
    </div>

    <form id="chat-form">
        <button type="button" class="plus-btn" id="open-sheet" title="Options">+</button>
        <input type="text" id="user-input" placeholder="Apna sawal likhein..." required autocomplete="off" />
        <button type="submit">Send</button>
    </form>

    <p class="disclaimer">Krishna इंसान नहीं है और इससे ग़लतियाँ हो सकती हैं। इसलिए, इसके जवाबों की दोबारा जाँच ज़रूर करें।</p>

    <!-- Sidebar History -->
    <div id="sidebar-overlay"></div>
    <div id="sidebar">
        <div class="sb-head">
            <h3>Krishna AI</h3>
            <button type="button" class="sb-close" id="close-sidebar">✕</button>
        </div>
        <input type="text" id="sb-search" placeholder="🔍 Chat khojein..." oninput="renderHistory()">
        <div class="sb-menu">
  <button type="button" class="sb-item" onclick="sbAction('Images')">Images</button>
  <button type="button" class="sb-item" onclick="sbAction('Library')">Library</button>
  <button type="button" class="sb-item" onclick="sbAction('Customize')">Customize</button>
  <button type="button" class="sb-item" onclick="sbAction('Projects')">Projects</button>
  <button type="button" class="sb-item" onclick="sbAction('Remote')">Remote</button>
  <button type="button" class="sb-item" onclick="sbAction('Explore')">Explore</button>
</div>
<div class="sb-sec-title">Pinned</div>
<div class="sb-menu" id="pinned-list"></div>
<div class="sb-sec-title">Chats</div>
<div id="history-list"></div>
        <div class="sb-footer">
            <button type="button" class="sb-new-btn" onclick="startNewChat()">✏️ New Chat</button>
        </div>
    </div>

    <!-- Hidden file inputs -->
    <input type="file" id="pick-photo" accept="image/*" hidden>
    <input type="file" id="pick-camera" accept="image/*" capture="environment" hidden>
    <input type="file" id="pick-file" hidden>

    <!-- Plus Bottom Sheet -->
    <div class="overlay" id="sheet-overlay"></div>
    <div class="bottom-sheet" id="bottom-sheet">
        <div class="sheet-grid">
            <button type="button" class="grid-btn" onclick="triggerFile('pick-photo')">
                <span class="icon">🖼️</span><span>फ़ोटो</span>
            </button>
            <button type="button" class="grid-btn" onclick="triggerFile('pick-camera')">
                <span class="icon">📷</span><span>कैमरा</span>
            </button>
            <button type="button" class="grid-btn" onclick="triggerFile('pick-file')">
                <span class="icon">📎</span><span>फ़ाइलें</span>
            </button>
        </div>
        <div class="sheet-list">
            <button type="button" class="list-btn" onclick="setMode('इमेज बनाएँ', 'Ek detailed image prompt banao: ')">
                <span class="icon">🎨</span>
                <div>
                    <div class="title">इमेज बनाएँ</div>
                    <div class="desc">किसी भी आइडिया को विज़ुअलाइज़ करके उसमें बदलाव करें</div>
                </div>
            </button>
            <button type="button" class="list-btn" onclick="setMode('Canvas', 'Saaf code/content Canvas style mein likho: ')">
                <span class="icon">🧩</span>
                <div>
                    <div class="title">Canvas</div>
                    <div class="desc">कोडिंग करें, कॉन्टेंट लिखें या स्लाइड बनाएँ</div>
                </div>
            </button>
            <button type="button" class="list-btn" onclick="setMode('गाइडेड लर्निंग', 'Mujhe step-by-step aasan bhasha mein sikhao: ')">
                <span class="icon">📖</span>
                <div>
                    <div class="title">गाइडेड लर्निंग</div>
                    <div class="desc">सिलसिलेवार तरीक़े से मदद पाएँ</div>
                </div>
            </button>
        </div>
    </div>

    <!-- Model & Reasoning Bottom Sheet -->
    <div class="overlay" id="model-overlay"></div>
    <div class="bottom-sheet" id="model-sheet">
        <div class="sel-row" onclick="selectMode('auto', 'ऑटो')">
            <div class="sel-check" id="chk-auto">✓</div>
            <div class="sel-text">
                <div class="sel-title">ऑटो</div>
                <div class="sel-desc">आपकी ज़रूरतों के मुताबिक़ काम करता है</div>
            </div>
        </div>
        <div class="sel-row" onclick="selectMode('daily', 'रोज़मर्रा')">
            <div class="sel-check" id="chk-daily"></div>
            <div class="sel-text">
                <div class="sel-title">रोज़मर्रा के कामों में मदद <span class="sel-badge">नया</span></div>
                <div class="sel-desc">तेज़ और आसान जवाब</div>
            </div>
        </div>
        <div class="sel-row" onclick="selectMode('deep', 'विश्लेषण')">
            <div class="sel-check" id="chk-deep"></div>
            <div class="sel-text">
                <div class="sel-title">बारीकी से विश्लेषण करना</div>
                <div class="sel-desc">गहराई से समझकर जवाब</div>
            </div>
        </div>

        <hr class="sel-divider">
        <div class="sel-sec-title">रीज़निंग का लेवल</div>

        <div class="sel-row" onclick="selectReasoning('low')">
            <div class="sel-check" id="rchk-low"></div>
            <div class="sel-text">
                <div class="sel-title">कम</div>
                <div class="sel-desc">तेज़ और असरदार</div>
            </div>
        </div>
        <div class="sel-row" onclick="selectReasoning('medium')">
            <div class="sel-check" id="rchk-medium">✓</div>
            <div class="sel-text">
                <div class="sel-title">सामान्य</div>
                <div class="sel-desc">ज़रूरत के मुताबिक़</div>
            </div>
        </div>
        <div class="sel-row" onclick="selectReasoning('high')">
            <div class="sel-check" id="rchk-high"></div>
            <div class="sel-text">
                <div class="sel-title">ज़्यादा</div>
                <div class="sel-desc">ज़्यादा गहराई से</div>
            </div>
        </div>
    </div>

    <script>
        const chatBox = document.getElementById('chat-box');
        const form = document.getElementById('chat-form');
        const input = document.getElementById('user-input');
        const sheet = document.getElementById('bottom-sheet');
        const overlay = document.getElementById('sheet-overlay');
        const modelSheet = document.getElementById('model-sheet');
        const modelOverlay = document.getElementById('model-overlay');
        const sidebar = document.getElementById('sidebar');
        const sbOverlay = document.getElementById('sidebar-overlay');
        const historyList = document.getElementById('history-list');
        const sbSearch = document.getElementById('sb-search');
        const modeBar = document.getElementById('mode-bar');
        const modeText = document.getElementById('mode-text');

        let kaiVoice = localStorage.getItem('kaiVoice') || 'hi-IN-MadhurNeural';
let kaiImages = JSON.parse(localStorage.getItem('kaiImages') || '[]');

function closeKaiModal() {
  document.getElementById('kai-modal-bg').classList.remove('open');
}

function sbAction(name) {
  if (typeof closeSidebar === 'function') closeSidebar();
  const bg = document.getElementById('kai-modal-bg');
  const title = document.getElementById('kai-modal-title');
  const body = document.getElementById('kai-modal-body');

  if (name === 'Images') {
    title.textContent = 'Images Gallery';
    if (kaiImages.length === 0) {
      body.innerHTML = '<p style="color:#94a3b8;font-size:14px;">Abhi koi saved image nahi hai. Chat mein photo upload karke 4K banayein, wo yahan aa jayegi.</p>';
    } else {
      body.innerHTML = '<div class="kai-img-grid">' + kaiImages.map((src, i) =>
        `<div class="kai-img-card"><img src="${src}"><a href="${src}" download="krishna_${i+1}.jpg">Download</a></div>`
      ).join('') + '</div>';
    }
    bg.classList.add('open');
  } else if (name === 'Customize') {
    title.textContent = 'Customize Krishna AI';
    body.innerHTML = `
      <div class="kai-field">
        <label>AI Voice</label>
        <select id="kai-voice-sel">
          <option value="hi-IN-MadhurNeural" ${kaiVoice==='hi-IN-MadhurNeural'?'selected':''}>Deep Male (Madhur)</option>
          <option value="hi-IN-SwaraNeural" ${kaiVoice==='hi-IN-SwaraNeural'?'selected':''}>Clear Female (Swara)</option>
        </select>
      </div>
      <button type="button" class="kai-save-btn" onclick="saveKaiSettings()">Save Settings</button>
    `;
    bg.classList.add('open');
  } else if (name === 'Library') {
    title.textContent = 'Saved Library';
    renderLibraryBody();
    bg.classList.add('open');
  } else if (name === 'Projects') {
    title.textContent = 'Projects';
    renderProjectsBody();
    bg.classList.add('open');
  } else if (name === 'Pinned Chat') {
    title.textContent = 'Manage Pinned';
    renderPinnedManager();
    bg.classList.add('open');
  } else if (name === 'Remote') {
    title.textContent = 'Remote Access';
    renderRemoteBody();
    bg.classList.add('open');
  } else if (name === 'Explore') {
    title.textContent = 'Explore AI Modes';
    renderExploreBody();
    bg.classList.add('open');
  } else {
    alert(name + ' section ready hai!');
  }
}


let kaiLibrary = JSON.parse(localStorage.getItem('kaiLibrary') || '[]');

function renderLibraryBody() {
  const body = document.getElementById('kai-modal-body');
  let itemsHtml = kaiLibrary.length === 0
    ? '<p style="color:#94a3b8;font-size:13px;margin-top:10px;">Abhi Library khali hai. Upar apna koi note ya prompt save karein.</p>'
    : kaiLibrary.map((item, i) => `
        <div style="background:#0f172a;padding:10px;border-radius:10px;margin-top:8px;border:1px solid #334155;">
          <div style="font-size:13px;color:#f1f5f9;word-break:break-word;">${item}</div>
          <div style="display:flex;gap:8px;margin-top:8px;">
            <button type="button" onclick="useLibItem(${i})" style="flex:1;padding:6px;border:none;border-radius:8px;background:#3b82f6;color:#fff;font-size:12px;cursor:pointer;">Use</button>
            <button type="button" onclick="delLibItem(${i})" style="padding:6px 10px;border:none;border-radius:8px;background:#ef4444;color:#fff;font-size:12px;cursor:pointer;">Delete</button>
          </div>
        </div>
      `).join('');

  body.innerHTML = `
    <textarea id="kai-lib-input" rows="2" placeholder="Note ya prompt likhein..." style="width:100%;padding:10px;border-radius:10px;background:#0f172a;color:#fff;border:1px solid #334155;resize:none;box-sizing:border-box;"></textarea>
    <button type="button" class="kai-save-btn" style="margin-top:8px;" onclick="addLibItem()">+ Save to Library</button>
    <div style="margin-top:10px;">${itemsHtml}</div>
  `;
}

function addLibItem() {
  const inp = document.getElementById('kai-lib-input');
  const val = inp.value.trim();
  if (!val) return;
  kaiLibrary.unshift(val);
  localStorage.setItem('kaiLibrary', JSON.stringify(kaiLibrary));
  renderLibraryBody();
}

function delLibItem(i) {
  kaiLibrary.splice(i, 1);
  localStorage.setItem('kaiLibrary', JSON.stringify(kaiLibrary));
  renderLibraryBody();
}

function useLibItem(i) {
  const box = document.querySelector('input[name="message"], #msg, #message, textarea');
  if (box) {
    box.value = kaiLibrary[i];
    box.focus();
  }
  closeKaiModal();
}


let kaiProjects = JSON.parse(localStorage.getItem('kaiProjects') || '[]');

function renderProjectsBody() {
  const body = document.getElementById('kai-modal-body');
  let listHtml = kaiProjects.length === 0
    ? '<p style="color:#94a3b8;font-size:13px;margin-top:10px;">Abhi koi project nahi hai. Upar naya project banayein.</p>'
    : kaiProjects.map((p, i) => `
        <div style="background:#0f172a;padding:10px;border-radius:10px;margin-top:8px;border:1px solid #334155;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong style="font-size:14px;color:#38bdf8;">${p.name}</strong>
            <button type="button" onclick="delProject(${i})" style="padding:4px 8px;border:none;border-radius:6px;background:#ef4444;color:#fff;font-size:11px;cursor:pointer;">Delete</button>
          </div>
          <div style="font-size:12px;color:#cbd5e1;margin-top:6px;word-break:break-word;">${p.note || 'Koi note nahi hai'}</div>
          <button type="button" onclick="useProjectPrompt(${i})" style="margin-top:8px;width:100%;padding:6px;border:none;border-radius:8px;background:#3b82f6;color:#fff;font-size:12px;cursor:pointer;">Chat mein Start karein</button>
        </div>
      `).join('');

  body.innerHTML = `
    <input type="text" id="kai-proj-name" placeholder="Project ka naam (jaise: Coding, Study)..." style="width:100%;padding:10px;border-radius:10px;background:#0f172a;color:#fff;border:1px solid #334155;box-sizing:border-box;margin-bottom:8px;">
    <input type="text" id="kai-proj-note" placeholder="Chhota description ya goal..." style="width:100%;padding:10px;border-radius:10px;background:#0f172a;color:#fff;border:1px solid #334155;box-sizing:border-box;margin-bottom:8px;">
    <button type="button" class="kai-save-btn" onclick="addProject()">+ Naya Project Banayein</button>
    <div style="margin-top:10px;">${listHtml}</div>
  `;
}

function addProject() {
  const name = document.getElementById('kai-proj-name').value.trim();
  const note = document.getElementById('kai-proj-note').value.trim();
  if (!name) return;
  kaiProjects.unshift({ name, note });
  localStorage.setItem('kaiProjects', JSON.stringify(kaiProjects));
  renderProjectsBody();
}

function delProject(i) {
  kaiProjects.splice(i, 1);
  localStorage.setItem('kaiProjects', JSON.stringify(kaiProjects));
  renderProjectsBody();
}

function useProjectPrompt(i) {
  const p = kaiProjects[i];
  const box = document.querySelector('input[name="message"], #msg, #message, textarea');
  if (box) {
    box.value = `[Project: ${p.name}] ${p.note ? p.note + ' - ' : ''}Ismein madad karein: `;
    box.focus();
  }
  closeKaiModal();
}


let kaiPinned = JSON.parse(localStorage.getItem('kaiPinned') || '[]');

function renderSidebarPinned() {
  const box = document.getElementById('pinned-list');
  if (!box) return;
  let html = kaiPinned.map((p, i) => `
    <div style="display:flex;align-items:center;gap:4px;">
      <button type="button" class="sb-item" style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" onclick="openPinnedItem(${i})">📌 ${p.title}</button>
      <button type="button" onclick="unpinItem(${i})" title="Unpin" style="background:none;border:none;color:#94a3b8;cursor:pointer;font-size:12px;padding:4px 6px;">✕</button>
    </div>
  `).join('');
  html += `<button type="button" class="sb-item" style="color:#38bdf8;font-size:13px;" onclick="sbAction('Pinned Chat')">+ Pin Chat / Note</button>`;
  box.innerHTML = html;
}

function renderPinnedManager() {
  const body = document.getElementById('kai-modal-body');
  let chatOpts = (typeof allChats !== 'undefined' && allChats.length > 0)
    ? allChats.map(ch => `<option value="${ch.id}">${ch.title}</option>`).join('')
    : '';
  body.innerHTML = `
    <div class="kai-field">
      <label>Chat ka naam (Pinned mein dikhega)</label>
      <input type="text" id="kai-pin-title" placeholder="Jaise: Coding Help, Notes..." style="width:100%;padding:10px;border-radius:10px;background:#0f172a;color:#fff;border:1px solid #334155;box-sizing:border-box;">
    </div>
    ${chatOpts ? `
    <div class="kai-field">
      <label>Ya existing chat chunein (Optional)</label>
      <select id="kai-pin-chatid">
        <option value="">-- Koi bhi nahi --</option>
        ${chatOpts}
      </select>
    </div>` : ''}
    <button type="button" class="kai-save-btn" onclick="addPinnedItem()">Pin Karein</button>
  `;
}

function addPinnedItem() {
  const titleInp = document.getElementById('kai-pin-title');
  const sel = document.getElementById('kai-pin-chatid');
  const chatId = sel ? sel.value : '';
  let title = titleInp.value.trim();
  if (!title && sel && sel.selectedIndex > 0) {
    title = sel.options[sel.selectedIndex].text;
  }
  if (!title) return;
  kaiPinned.unshift({ title, chatId });
  localStorage.setItem('kaiPinned', JSON.stringify(kaiPinned));
  renderSidebarPinned();
  closeKaiModal();
}

function unpinItem(i) {
  kaiPinned.splice(i, 1);
  localStorage.setItem('kaiPinned', JSON.stringify(kaiPinned));
  renderSidebarPinned();
}

function openPinnedItem(i) {
  const p = kaiPinned[i];
  if (p.chatId && typeof loadChat === 'function') {
    loadChat(p.chatId);
  } else {
    const box = document.querySelector('input[name="message"], #msg, #message, textarea');
    if (box) { box.value = p.title; box.focus(); }
  }
  if (typeof closeSidebar === 'function') closeSidebar();
}

document.addEventListener('DOMContentLoaded', renderSidebarPinned);
setTimeout(renderSidebarPinned, 500);


function renderRemoteBody() {
  const body = document.getElementById('kai-modal-body');
  const url = window.location.origin;
  body.innerHTML = `
    <div style="background:#0f172a;padding:12px;border-radius:10px;border:1px solid #334155;margin-bottom:12px;">
      <div style="font-size:12px;color:#94a3b8;">Server Status</div>
      <div style="font-size:14px;color:#4ade80;font-weight:bold;margin-top:4px;">● Online (Port 5000)</div>
    </div>
    <div class="kai-field">
      <label>Current URL</label>
      <input type="text" id="kai-remote-url" value="${url}" readonly style="width:100%;padding:10px;border-radius:10px;background:#0f172a;color:#e2e8f0;border:1px solid #334155;box-sizing:border-box;">
    </div>
    <button type="button" class="kai-save-btn" onclick="copyRemoteUrl()">Copy Link</button>
    <p style="font-size:12px;color:#94a3b8;margin-top:10px;line-height:1.4;">Same Wi-Fi/hotspot par kisi doosre phone ya PC se kholne ke liye Termux mein dikhne wala <b>192.x.x.x:5000</b> address browser mein dalein.</p>
  `;
}

function copyRemoteUrl() {
  const inp = document.getElementById('kai-remote-url');
  if (inp) {
    inp.select();
    if (navigator.clipboard) navigator.clipboard.writeText(inp.value);
    else document.execCommand('copy');
    alert('Link copy ho gaya!');
  }
}

const kaiExploreItems = [
  { name: 'Study Tutor', desc: 'Koi bhi topic aasan Hindi/Hinglish mein samjhein', prompt: 'Mujhe ek aasan example ke saath yeh topic samjhao: ' },
  { name: 'Python Coder', desc: 'Code likhwane ya error theek karne ke liye', prompt: 'Mujhe Python mein ek simple code likh kar do jo: ' },
  { name: 'YouTube Script', desc: 'Shorts ya video ke liye idea aur script', prompt: 'Ek engaging YouTube Shorts script likho is topic par: ' },
  { name: 'Story & Jokes', desc: 'Mazedaar kahani ya jokes sunne ke liye', prompt: 'Ek funny aur clean Hinglish joke ya short story sunao.' }
];

function renderExploreBody() {
  const body = document.getElementById('kai-modal-body');
  body.innerHTML = kaiExploreItems.map((item, i) => `
    <div style="background:#0f172a;padding:12px;border-radius:10px;margin-bottom:8px;border:1px solid #334155;cursor:pointer;" onclick="useExploreItem(${i})">
      <div style="font-size:14px;color:#38bdf8;font-weight:bold;">${item.name}</div>
      <div style="font-size:12px;color:#cbd5e1;margin-top:4px;">${item.desc}</div>
    </div>
  `).join('');
}

function useExploreItem(i) {
  const box = document.querySelector('input[name="message"], #msg, #message, textarea');
  if (box) {
    box.value = kaiExploreItems[i].prompt;
    box.focus();
  }
  closeKaiModal();
}

function saveKaiSettings() {
  kaiVoice = document.getElementById('kai-voice-sel').value;
  localStorage.setItem('kaiVoice', kaiVoice);
  closeKaiModal();
  alert('Settings save ho gayi!');
}
let allChats = [];
        let currentChatId = null;
        let messages = [];
        let activePrefix = '';
        let selectedMode = 'auto';
        let selectedReasoning = 'medium';

        function showWelcome() {
            chatBox.innerHTML = `
                <div class="welcome">
                    <img src="/static/logo.png" alt="Krishna AI">
                    <h2>Namaste! Krishna AI</h2>
                    <p>Aaj aap kis cheez mein madad chahte hain?</p>
                    <div class="chips">
                        <button type="button" class="chip" onclick="quickAsk('Mujhe ek chhoti si hindi kavita sunao')">✍️ कविता लिखो</button>
                        <button type="button" class="chip" onclick="quickAsk('Python loop aasan bhasha mein samjhao')">💻 कोड समझाओ</button>
                        <button type="button" class="chip" onclick="quickAsk('Exam ki taiyari ke 5 smart tips do')">📚 पढ़ाई में मदद</button>
                        <button type="button" class="chip" onclick="quickAsk('Ek clean funny joke sunao')">😄 मज़ाक सुनाओ</button>
                    </div>
                </div>
            `;
        }
        function quickAsk(text) {
            input.value = text;
            form.dispatchEvent(new Event('submit'));
        }

        // Model & Reasoning Selector
        document.getElementById('open-model-sheet').onclick = () => {
            modelOverlay.style.display = 'block';
            setTimeout(() => modelSheet.classList.add('open'), 10);
        };
        function closeModelSheet() {
            modelSheet.classList.remove('open');
            setTimeout(() => modelOverlay.style.display = 'none', 220);
        }
        modelOverlay.onclick = closeModelSheet;

        function selectMode(id, label) {
            selectedMode = id;
            document.getElementById('current-model-label').textContent = label;
            ['auto', 'daily', 'deep'].forEach(k => {
                document.getElementById('chk-' + k).textContent = (k === id) ? '✓' : '';
            });
            closeModelSheet();
        }
        function selectReasoning(level) {
            selectedReasoning = level;
            ['low', 'medium', 'high'].forEach(k => {
                document.getElementById('rchk-' + k).textContent = (k === level) ? '✓' : '';
            });
            closeModelSheet();
        }

        // Sidebar open/close
        function openSidebar() {
            fetchHistory();
            sbOverlay.style.display = 'block';
            setTimeout(() => sidebar.classList.add('open'), 10);
        }
        function closeSidebar() {
            sidebar.classList.remove('open');
            setTimeout(() => sbOverlay.style.display = 'none', 220);
        }
        document.getElementById('open-sidebar').onclick = openSidebar;
        document.getElementById('close-sidebar').onclick = closeSidebar;
        sbOverlay.onclick = closeSidebar;

        async function fetchHistory() {
            const res = await fetch('/chats');
            allChats = await res.json();
            renderHistory();
        }
        function renderHistory() {
            const q = sbSearch.value.trim().toLowerCase();
            historyList.innerHTML = '';
            const filtered = allChats.filter(c => c.title.toLowerCase().includes(q));
            if (filtered.length === 0) {
                historyList.innerHTML = '<div style="color:#64748b; font-size:13px; text-align:center; padding:20px;">Koi saved chat nahi mili</div>';
                return;
            }
            filtered.forEach(c => {
                const div = document.createElement('div');
                div.className = 'hist-item' + (c.id === currentChatId ? ' active' : '');
                const titleSpan = document.createElement('span');
                titleSpan.className = 'hist-title';
                titleSpan.textContent = c.title;
                titleSpan.onclick = () => loadChat(c.id);

                const delBtn = document.createElement('button');
                delBtn.className = 'hist-del';
                delBtn.textContent = '🗑️';
                delBtn.onclick = (e) => {
                    e.stopPropagation();
                    deleteChat(c.id);
                };

                div.appendChild(titleSpan);
                div.appendChild(delBtn);
                historyList.appendChild(div);
            });
        }
        function loadChat(id) {
            const found = allChats.find(c => c.id === id);
            if (!found) return;
            currentChatId = found.id;
            messages = found.messages.slice();
            chatBox.innerHTML = '';
            messages.forEach(m => {
                addMsg(m.display || m.content, m.role === 'user' ? 'user' : 'ai');
            });
            closeSidebar();
        }
        async function deleteChat(id) {
            await fetch('/chats/' + id, { method: 'DELETE' });
            if (currentChatId === id) startNewChat();
            fetchHistory();
        }
        function startNewChat() {
            currentChatId = null;
            messages = [];
            showWelcome();
            clearMode();
            closeSidebar();
            input.focus();
        }

        // Plus Bottom sheet
        function openSheet() {
            overlay.style.display = 'block';
            setTimeout(() => sheet.classList.add('open'), 10);
        }
        function closeSheet() {
            sheet.classList.remove('open');
            setTimeout(() => overlay.style.display = 'none', 220);
        }
        document.getElementById('open-sheet').onclick = openSheet;
        overlay.onclick = closeSheet;

        function setMode(name, prefix) {
            activePrefix = prefix;
            modeText.textContent = 'Mode: ' + name;
            modeBar.style.display = 'flex';
            closeSheet();
            input.focus();
        }
        function clearMode() {
            activePrefix = '';
            modeBar.style.display = 'none';
        }

        function triggerFile(id) {
            closeSheet();
            document.getElementById(id).click();
        }
        ['pick-photo', 'pick-camera', 'pick-file'].forEach(id => {
            document.getElementById(id).addEventListener('change', (e) => {
                const file = e.target.files[0];
                if (file) {
                    modeText.textContent = 'Selected: ' + file.name + ' (text-only mode)';
                    modeBar.style.display = 'flex';
                }
            });
        });

        function addMsg(text, cls) {
            const w = chatBox.querySelector('.welcome');
            if (w) w.remove();

            const div = document.createElement('div');
            div.className = 'msg ' + cls;
            div.textContent = text;
            chatBox.appendChild(div);

            if (cls === 'ai') {
                const actions = document.createElement('div');
                actions.className = 'ai-actions';
                actions.innerHTML = `
                    <div class="action-left">
                        <button type="button" title="Like" onclick="this.style.color='#38bdf8'">👍</button>
                        <button type="button" title="Dislike" onclick="this.style.color='#f43f5e'">👎</button>
                        <button type="button" title="Copy" class="copy-btn">📋</button>
                        <button type="button" title="Share" class="share-btn">🔗</button>
                    </div>
                    <button type="button" title="Sunne ke liye" class="speak-btn">🔊</button>
                `;
                actions.querySelector('.copy-btn').onclick = () => {
                    navigator.clipboard.writeText(text);
                    alert('Copied!');
                };
                actions.querySelector('.share-btn').onclick = () => {
                    if (navigator.share) navigator.share({ text });
                    else alert('Share supported nahi hai');
                };
                actions.querySelector('.speak-btn').onclick = () => {
                    const u = new SpeechSynthesisUtterance(text);
                    u.lang = 'hi-IN';
                    speechSynthesis.cancel();
                    fetch('/speak', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: text, voice: kaiVoice })
            }).then(r => r.json()).then(d => {
                if (d.audio) new Audio(d.audio).play();
            });
                };
                chatBox.appendChild(actions);
            }
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const raw = input.value.trim();
            if (!raw) return;
            const text = activePrefix + raw;
            addMsg(raw, 'user');
            messages.push({ role: 'user', content: text, display: raw });
            input.value = '';

            const res = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    chat_id: currentChatId,
                    title: raw.slice(0, 40),
                    mode: selectedMode,
                    reasoning: selectedReasoning,
                    messages: messages
                })
            });
            const data = await res.json();
            currentChatId = data.chat_id;
            addMsg(data.reply, 'ai');
            messages.push({ role: 'assistant', content: data.reply, display: data.reply });
        });

        showWelcome();
        fetchHistory();
    </script>

<div class="kai-modal-bg" id="kai-modal-bg" onclick="if(event.target===this)closeKaiModal()">
  <div class="kai-modal">
    <div class="kai-modal-head">
      <span id="kai-modal-title">Title</span>
      <button type="button" class="kai-modal-close" onclick="closeKaiModal()">✕</button>
    </div>
    <div id="kai-modal-body"></div>
  </div>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

@app.route("/chats", methods=["GET"])
def get_chats():
    return jsonify(load_chats())

@app.route("/chats/<chat_id>", methods=["DELETE"])
def delete_chat(chat_id):
    chats = [c for c in load_chats() if c["id"] != chat_id]
    save_chats(chats)
    return jsonify({"ok": True})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    chat_id = data.get("chat_id") or str(uuid.uuid4())
    title = data.get("title") or "New Chat"
    mode = data.get("mode", "auto")
    reasoning = data.get("reasoning", "medium")
    raw_messages = data.get("messages", [])

    mode_prompts = {
        "auto": "Aap Krishna AI hain. User ki zaroorat ke hisaab se saaf aur madadgar jawab dein.",
        "daily": "Aap Krishna AI hain. Rozmarra ke kaamon ke liye seedha, aasan aur tezz jawab dein.",
        "deep": "Aap Krishna AI hain. Har sawal ka bariki se vishleshan karke gehrai se jawab dein."
    }
    reason_prompts = {
        "low": " Jawab chhota aur to-the-point rakhein.",
        "medium": " Jawab santulit aur spasht rakhein.",
        "high": " Step-by-step soch kar poori detail mein jawab dein."
    }
    system_prompt = mode_prompts.get(mode, mode_prompts["auto"]) + reason_prompts.get(reasoning, "")

    api_messages = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]} for m in raw_messages
    ]

    payload = {"model": "sarvam-105b", "messages": api_messages}
    try:
        r = requests.post(URL, headers=HEADERS, json=payload)
        reply = r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        reply = f"Error: {e}"

    updated_messages = raw_messages + [{"role": "assistant", "content": reply, "display": reply}]

    chats = load_chats()
    existing = next((c for c in chats if c["id"] == chat_id), None)
    if existing:
        existing["messages"] = updated_messages
    else:
        chats.insert(0, {"id": chat_id, "title": title, "messages": updated_messages})
    save_chats(chats)

    return jsonify({"reply": reply, "chat_id": chat_id})


import asyncio, base64, edge_tts

@app.route("/speak", methods=["POST"])
def speak():
    text = request.json.get("text", "")
    voice = request.json.get("voice", "hi-IN-MadhurNeural")
    if not text:
        return jsonify({"error": "Text nahi mila"}), 400
    async def generate():
        communicate = edge_tts.Communicate(text, voice, rate="-5%", pitch="-10Hz")
        audio_bytes = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes += chunk["data"]
        return audio_bytes
    audio_data = asyncio.run(generate())
    b64 = base64.b64encode(audio_data).decode("utf-8")
    return jsonify({"audio": f"data:audio/mp3;base64,{b64}"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)