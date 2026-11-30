from flask import Flask, render_template_string, request, jsonify, Response
import requests
import os

app = Flask(__name__)

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID")

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ThaiBridge</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: linear-gradient(135deg, #a50000 0%, #2c2c8a 100%); min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px; }
.container { background: white; border-radius: 20px; box-shadow: 0 20px 60px rgba(0,0,0,0.3); max-width: 500px; width: 100%; padding: 40px; }
h1 { text-align: center; color: #333; margin-bottom: 6px; font-size: 30px; }
.subtitle { text-align: center; color: #666; margin-bottom: 20px; font-size: 13px; }
.flag { text-align: center; font-size: 28px; margin-bottom: 15px; }
.lang-label { text-align: center; font-size: 12px; color: #999; margin-bottom: 8px; }
.lang-section { display: flex; gap: 10px; margin-bottom: 25px; }
.lang-btn { flex: 1; padding: 12px; border: 2px solid #ddd; background: white; border-radius: 10px; cursor: pointer; font-weight: 600; font-size: 15px; transition: all 0.3s; }
.lang-btn.active { background: #a50000; color: white; border-color: #a50000; }
input { width: 100%; padding: 12px; margin-bottom: 15px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px; }
.record-section { text-align: center; margin: 20px 0; }
.record-btn { width: 110px; height: 110px; border-radius: 50%; border: none; background: #a50000; color: white; font-size: 44px; cursor: pointer; margin: 0 auto; transition: all 0.3s; display: flex; align-items: center; justify-content: center; }
.record-btn:hover { background: #7a0000; }
.record-btn.recording { background: #ff4757; animation: pulse 1s infinite; }
@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.1); } }
.status { text-align: center; color: #666; font-size: 13px; margin-top: 10px; min-height: 20px; }
.main-btn { width: 100%; padding: 13px; border: none; border-radius: 8px; background: #a50000; color: white; cursor: pointer; font-weight: 700; margin-bottom: 10px; transition: all 0.3s; font-size: 15px; }
.main-btn:hover { background: #7a0000; }
.main-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.download-btn { width: 100%; padding: 10px; border: 2px solid #2ed573; border-radius: 8px; background: white; color: #2ed573; cursor: pointer; font-weight: 600; margin-bottom: 10px; transition: all 0.3s; font-size: 14px; }
.download-btn:hover { background: #2ed573; color: white; }
.clear-btn { width: 100%; padding: 10px; border: 2px solid #ddd; border-radius: 8px; background: white; color: #999; cursor: pointer; font-weight: 600; margin-bottom: 10px; transition: all 0.3s; font-size: 14px; }
.clear-btn:hover { border-color: #ff4757; color: #ff4757; }
.result { background: #f5f5f5; padding: 15px; border-radius: 8px; margin-top: 10px; display: none; }
.result.show { display: block; }
.result-title { font-weight: 700; margin-bottom: 8px; color: #333; font-size: 13px; text-transform: uppercase; letter-spacing: 0.5px; }
.result-text { font-size: 14px; line-height: 1.8; color: #444; white-space: pre-wrap; }
.result-text.thai { font-size: 16px; line-height: 2.2; font-family: 'Segoe UI', Tahoma, Arial, sans-serif; }
.divider { border: none; border-top: 1px solid #ddd; margin: 12px 0; }
.section-box { background: #fff; border: 1px solid #e0e0e0; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
.section-box.thai-box { border-left: 4px solid #a50000; }
.section-box.english-box { border-left: 4px solid #2b7fcc; }
.voice-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 15px; font-size: 14px; color: #555; }
.voice-row label { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.voice-row input { width: auto; margin: 0; transform: scale(1.3); }
.replay-btn { padding: 8px 14px; border: 2px solid #a50000; border-radius: 8px; background: white; color: #a50000; cursor: pointer; font-weight: 600; font-size: 14px; }
.replay-btn:disabled { opacity: 0.4; cursor: not-allowed; }
</style>
</head>
<body>
<div class="container">
<div class="flag">🇹🇭 🌉 🇬🇧</div>
<h1>ThaiBridge</h1>
<p class="subtitle">Thai ↔ English • Voice Translation</p>

<div class="lang-label">I am speaking / ฉันกำลังพูด:</div>
<div class="lang-section">
  <button class="lang-btn active" id="lang_th" onclick="setLang('th')">🇹🇭 ภาษาไทย</button>
  <button class="lang-btn" id="lang_en" onclick="setLang('en')">🇬🇧 English</button>
</div>

<input type="text" id="session_title" placeholder="Session title / ชื่อเรื่อง...">

<div class="voice-row">
  <label><input type="checkbox" id="speak_toggle" checked> 🔊 Speak / อ่านออกเสียง</label>
  <div style="display:flex; gap:6px;">
    <button class="replay-btn" id="replay_btn" onclick="replayAudio()" disabled>🔁 Replay</button>
    <button class="replay-btn" id="save_audio_btn" onclick="saveAudio()" disabled>💾 Audio</button>
  </div>
</div>

<div class="record-section">
  <button class="record-btn" id="record_btn" onclick="toggleRecord()">🎙️</button>
  <div class="status" id="status">กดเพื่อบันทึก / Click to record</div>
</div>

<button class="main-btn" id="submit_btn" onclick="process()" disabled>🔄 Translate / แปลภาษา</button>
<button class="download-btn" id="download_btn" onclick="downloadAndClear()" style="display:none">💾 Download & Save / บันทึก</button>
<button class="clear-btn" onclick="clearAll()">🗑️ Clear / ล้าง</button>

<div id="result" class="result">
  <div class="section-box thai-box">
    <div class="result-title">🎙️ ข้อความต้นฉบับ (ไทย) / Original Thai</div>
    <div class="result-text thai" id="text_th"></div>
  </div>
  <div class="section-box english-box">
    <div class="result-title">🎙️ Original English Text</div>
    <div class="result-text" id="text_en"></div>
  </div>
  <div class="divider"></div>
  <div class="section-box english-box">
    <div class="result-title">🔄 English Translation</div>
    <div class="result-text" id="translation_en"></div>
  </div>
  <div class="section-box thai-box">
    <div class="result-title">🔄 คำแปลภาษาไทย / Thai Translation</div>
    <div class="result-text thai" id="translation_th"></div>
  </div>
</div>
</div>

<script>
let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let recordedAudio = null;
let selectedLang = 'th';
const player = new Audio();
let lastAudioUrl = null;
let lastAudioBlob = null;

// Hiljainen WAV, jolla iPhone-Safari avataan toistolle napin painalluksen aikana
function silentWavUrl() {
  const n = 800, buf = new ArrayBuffer(44 + n), v = new DataView(buf);
  const w = (o, t) => { for (let i = 0; i < t.length; i++) v.setUint8(o + i, t.charCodeAt(i)); };
  w(0, 'RIFF'); v.setUint32(4, 36 + n, true); w(8, 'WAVE'); w(12, 'fmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true);
  w(36, 'data'); v.setUint32(40, n, true);
  for (let i = 0; i < n; i++) v.setUint8(44 + i, 128);
  return URL.createObjectURL(new Blob([buf], { type: 'audio/wav' }));
}
const SILENT = silentWavUrl();

function unlockAudio() {
  try { player.src = SILENT; const p = player.play(); if (p) p.catch(() => {}); } catch (e) {}
}

async function speak(text, lang) {
  const res = await fetch('/speak', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: text, lang: lang })
  });
  if (!res.ok) {
    let msg = 'Speech failed';
    try { msg = (await res.json()).error; } catch (e) {}
    throw new Error(msg);
  }
  const blob = await res.blob();
  if (lastAudioUrl) URL.revokeObjectURL(lastAudioUrl);
  lastAudioBlob = new Blob([blob], { type: 'audio/mpeg' });
  lastAudioUrl = URL.createObjectURL(lastAudioBlob);
  document.getElementById('replay_btn').disabled = false;
  document.getElementById('save_audio_btn').disabled = false;
  player.src = lastAudioUrl;
  await player.play();
}

async function saveAudio() {
  if (!lastAudioBlob) return;
  const title = (document.getElementById('session_title').value || 'translation').replace(/[^a-zA-Z0-9_-]+/g, '_');
  const stamp = new Date().toISOString().slice(0,16).replace(/[:T]/g, '-');
  const name = 'thaibridge_' + title + '_' + stamp + '.mp3';
  const file = new File([lastAudioBlob], name, { type: 'audio/mpeg' });
  // iPhone: jakovalikko (Tallenna tiedostoihin, WhatsApp, AirDrop...)
  if (navigator.canShare && navigator.canShare({ files: [file] })) {
    try { await navigator.share({ files: [file], title: name }); return; }
    catch (e) { if (e.name === 'AbortError') return; }
  }
  // Tietokone: tavallinen lataus
  const url = URL.createObjectURL(file);
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function replayAudio() {
  if (!lastAudioUrl) return;
  player.src = lastAudioUrl;
  player.currentTime = 0;
  player.play().catch(e => alert('Audio error: ' + e.message));
}

function setLang(lang) {
  selectedLang = lang;
  document.querySelectorAll('.lang-btn').forEach(el => el.classList.remove('active'));
  document.getElementById('lang_' + lang).classList.add('active');
  document.getElementById('status').textContent = lang === 'th'
    ? 'กดเพื่อบันทึก / Click to record'
    : 'Click to record / กดเพื่อบันทึก';
}

function appendText(id, newText) {
  if (!newText) return;
  const el = document.getElementById(id);
  const sep = '\\n\\n— ' + new Date().toLocaleTimeString() + ' —\\n';
  el.textContent = el.textContent ? el.textContent + sep + newText : newText;
}

async function toggleRecord() {
  if (!isRecording) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const types = ['audio/mp4','audio/webm;codecs=opus','audio/webm','audio/ogg'];
      const mimeType = types.find(t => MediaRecorder.isTypeSupported(t)) || '';
      const options = mimeType ? { mimeType, audioBitsPerSecond: 128000 } : {};
      mediaRecorder = new MediaRecorder(stream, options);
      audioChunks = [];
      mediaRecorder.ondataavailable = e => { if (e.data && e.data.size > 0) audioChunks.push(e.data); };
      mediaRecorder.onstop = () => {
        const finalType = mediaRecorder.mimeType || mimeType || 'audio/mp4';
        recordedAudio = new Blob(audioChunks, { type: finalType });
        console.log('Recorded:', recordedAudio.size, 'bytes, type:', finalType);
        document.getElementById('submit_btn').disabled = false;
      };
      mediaRecorder.start(500);
      isRecording = true;
      document.getElementById('record_btn').textContent = '⏹️';
      document.getElementById('record_btn').classList.add('recording');
      document.getElementById('status').textContent = selectedLang === 'th' ? '🔴 กำลังบันทึก...' : '🔴 Recording...';
      document.getElementById('submit_btn').disabled = true;
    } catch (e) {
      alert('Microphone error: ' + e.message);
    }
  } else {
    mediaRecorder.stop();
    mediaRecorder.stream.getTracks().forEach(t => t.stop());
    isRecording = false;
    document.getElementById('record_btn').textContent = '🎙️';
    document.getElementById('record_btn').classList.remove('recording');
    document.getElementById('status').textContent = selectedLang === 'th'
      ? '✅ พร้อม! กดแปลภาษา'
      : '✅ Done! Press Translate';
  }
}

async function process() {
  if (!recordedAudio) return;
  const btn = document.getElementById('submit_btn');
  btn.disabled = true;
  btn.textContent = selectedLang === 'th' ? '⏳ กำลังแปล...' : '⏳ Translating...';
  const wantSpeech = document.getElementById('speak_toggle').checked;
  if (wantSpeech) unlockAudio();
  try {
    const ext = recordedAudio.type.includes('mp4') ? 'mp4'
      : recordedAudio.type.includes('ogg') ? 'ogg'
      : recordedAudio.type.includes('wav') ? 'wav' : 'webm';
    const filename = 'audio.' + ext;
    const formData = new FormData();
    formData.append('audio', recordedAudio, filename);
    formData.append('lang', selectedLang);
    const transcribeRes = await fetch('/transcribe', { method: 'POST', body: formData });
    const transcribeData = await transcribeRes.json();
    if (!transcribeRes.ok) throw new Error(transcribeData.error);

    const translateRes = await fetch('/translate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: transcribeData.text, lang: selectedLang })
    });
    const translateData = await translateRes.json();
    if (!translateRes.ok) throw new Error(translateData.error);

    if (selectedLang === 'th') {
      appendText('text_th', transcribeData.text);
      appendText('translation_en', translateData.translation);
    } else {
      appendText('text_en', transcribeData.text);
      appendText('translation_th', translateData.translation);
    }

    document.getElementById('result').classList.add('show');
    document.getElementById('download_btn').style.display = 'block';

    if (wantSpeech) {
      btn.textContent = '🔊 ...';
      const targetLang = selectedLang === 'th' ? 'en' : 'th';
      try { await speak(translateData.translation, targetLang); }
      catch (e) { alert('Voice error: ' + e.message); }
    }
  } catch (e) {
    alert('Error: ' + e.message);
  } finally {
    btn.disabled = false;
    btn.textContent = '🔄 Translate / แปลภาษา';
  }
}

function downloadAndClear() {
  const title = document.getElementById('session_title').value || 'session';
  let content = 'THAIBRIDGE - ' + title + '\\n';
  content += 'Date: ' + new Date().toLocaleString() + '\\n';
  content += '='.repeat(50) + '\\n\\n';
  const th = document.getElementById('text_th').textContent;
  const en = document.getElementById('text_en').textContent;
  const trEn = document.getElementById('translation_en').textContent;
  const trTh = document.getElementById('translation_th').textContent;
  if (th) content += 'THAI ORIGINAL:\\n' + th + '\\n\\n';
  if (en) content += 'ENGLISH ORIGINAL:\\n' + en + '\\n\\n';
  if (trEn) content += 'ENGLISH TRANSLATION:\\n' + trEn + '\\n\\n';
  if (trTh) content += 'THAI TRANSLATION:\\n' + trTh + '\\n';
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'thaibridge_' + title.replace(/\\s+/g,'_') + '_' + new Date().toISOString().slice(0,10) + '.txt';
  a.click();
  URL.revokeObjectURL(url);
  setTimeout(() => clearAll(), 500);
}

function clearAll() {
  ['text_th','text_en','translation_th','translation_en'].forEach(id => {
    document.getElementById(id).textContent = '';
  });
  document.getElementById('result').classList.remove('show');
  document.getElementById('submit_btn').disabled = true;
  document.getElementById('download_btn').style.display = 'none';
  document.getElementById('status').textContent = selectedLang === 'th'
    ? 'กดเพื่อบันทึก / Click to record'
    : 'Click to record / กดเพื่อบันทึก';
  document.getElementById('record_btn').textContent = '🎙️';
  recordedAudio = null;
  if (lastAudioUrl) { URL.revokeObjectURL(lastAudioUrl); lastAudioUrl = null; }
  lastAudioBlob = null;
  document.getElementById('replay_btn').disabled = true;
  document.getElementById('save_audio_btn').disabled = true;
}
</script>
</body>
</html>"""

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/transcribe', methods=['POST'])
def transcribe():
    try:
        audio_file = request.files['audio']
        lang = request.form.get('lang', 'th')
        whisper_lang = 'th' if lang == 'th' else 'en'
        r = requests.post(
            'https://api.openai.com/v1/audio/transcriptions',
            headers={'Authorization': f'Bearer {OPENAI_API_KEY}'},
            files={'file': (audio_file.filename or 'audio.webm', audio_file.read(), audio_file.content_type or 'audio/webm')},
            data={'model': 'whisper-1', 'language': whisper_lang},
            timeout=60
        )
        if r.status_code != 200:
            return jsonify({'error': r.text}), 500
        return jsonify({'text': r.json()['text']})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/translate', methods=['POST'])
def translate():
    try:
        data = request.json
        text = data['text']
        lang = data.get('lang', 'th')
        if lang == 'th':
            prompt = f"You are a professional medical interpreter. Translate the following Thai text to English accurately and completely. Return ONLY the English translation, nothing else.\n\nThai text: {text}"
        else:
            prompt = f"คุณเป็นล่ามทางการแพทย์มืออาชีพ แปลข้อความภาษาอังกฤษต่อไปนี้เป็นภาษาไทยอย่างถูกต้องและครบถ้วน ส่งคืนเฉพาะคำแปลภาษาไทยเท่านั้น ไม่มีอะไรอื่น\n\nEnglish text: {text}"
        r = requests.post(
            'https://api.anthropic.com/v1/messages',
            headers={
                'x-api-key': ANTHROPIC_API_KEY,
                'anthropic-version': '2023-06-01'
            },
            json={
            'model': 'claude-sonnet-5-5',

                'max_tokens': 2000,
                'messages': [{'role': 'user', 'content': prompt}]
            },
            timeout=30
        )
        if r.status_code != 200:
            return jsonify({'error': 'Translation failed (Claude ' + str(r.status_code) + '): ' + r.text[:300]}), 500
        result = r.json()
        # Kootaan vain tekstilohkot (uudet mallit voivat palauttaa muitakin lohkoja)
        translation = '\n'.join(
            b.get('text', '') for b in result.get('content', []) if b.get('type') == 'text'
        ).strip()
        if not translation:
            return jsonify({'error': 'Translation failed: no text in Claude response (stop_reason: '
                            + str(result.get('stop_reason')) + ')'}), 500
        return jsonify({'translation': translation})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/speak', methods=['POST'])
def speak():
    try:
        data = request.json
        text = (data.get('text') or '').strip()
        lang = data.get('lang', 'en')
        if not text:
            return jsonify({'error': 'No text'}), 400
        text = text[:4000]
        # 1) Oma kloonattu aani ElevenLabsista, jos avaimet on asetettu
        if ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID:
            # Flash ei tue thaita -> thaille eleven_v3, englannille nopea Flash
            model = 'eleven_v3' if lang == 'th' else 'eleven_flash_v2_5'
            r = requests.post(
                f'https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}?output_format=mp3_44100_128',
                headers={'xi-api-key': ELEVENLABS_API_KEY, 'Content-Type': 'application/json'},
                json={'text': text, 'model_id': model},
                timeout=90
            )
            if r.status_code == 200:
                return Response(r.content, mimetype='audio/mpeg')
            return jsonify({'error': 'ElevenLabs (' + str(r.status_code) + '): ' + r.text[:300]}), 500
        # 2) Varalla OpenAI:n valmisaani (tukee myos thaita)
        r = requests.post(
            'https://api.openai.com/v1/audio/speech',
            headers={'Authorization': f'Bearer {OPENAI_API_KEY}', 'Content-Type': 'application/json'},
            json={'model': 'gpt-4o-mini-tts', 'voice': 'alloy', 'input': text, 'response_format': 'mp3'},
            timeout=60
        )
        if r.status_code != 200:
            return jsonify({'error': 'OpenAI TTS (' + str(r.status_code) + '): ' + r.text[:300]}), 500
        return Response(r.content, mimetype='audio/mpeg')
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
