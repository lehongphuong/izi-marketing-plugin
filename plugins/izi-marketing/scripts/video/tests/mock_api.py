#!/usr/bin/env python3
"""mock_api.py — máy chủ giả lập Gemini / Chirp / FPT.AI / ElevenLabs / Pexels / Pixabay cho tests/run.sh (không mạng, không khoá thật).

Dùng: python3 mock_api.py <port-file> <file.mp3> <file.mp4>   → ghi cổng vào <port-file>, chạy tới khi bị kill.
Kiểm header/khoá như API thật (khoá giả: test-<engine>-key) và định dạng body; ghi nhật ký request vào <port-file>.log.
Gemini generateContent: ghi body từng request vào <port-file>.bodies (một dòng JSON {"model","body"}); model gemini-3.8-flash-tts và
ok-model trả audio; quota-model trả 429 hết hạn mức ngày (PerDay, kèm retryDelay như API thật); model khác 404.
"""
import base64, io, json, math, os, struct, sys, threading, wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT_FILE, MP3, MP4 = sys.argv[1], sys.argv[2], sys.argv[3]
LOG = PORT_FILE + ".log"
BODIES = PORT_FILE + ".bodies"
TTS_OK = ("gemini-3.8-flash-tts", "ok-model")
QUOTA_DAY = {"error": {"code": 429, "status": "RESOURCE_EXHAUSTED",
                       "message": "You exceeded your current quota. Quota exceeded for metric: generativelanguage.googleapis.com/generate_requests_per_model_per_day, limit: 100",
                       "details": [{"@type": "type.googleapis.com/google.rpc.QuotaFailure",
                                    "violations": [{"quotaMetric": "generativelanguage.googleapis.com/generate_requests_per_model_per_day",
                                                    "quotaId": "GenerateRequestsPerDayPerProjectPerModel"}]},
                                   {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "37s"}]}}
FPT_HITS = {}
LOCK = threading.Lock()

def pcm(rate, secs, f=330.0):
    return b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * f * i / rate))) for i in range(int(rate * secs)))

def wav_bytes(rate, secs):
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm(rate, secs))
    return b.getvalue()

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def _log(self, extra=""):
        with LOCK, open(LOG, "a") as f: f.write(f"{self.command} {urlparse(self.path).path} {extra}\n")

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query); self._log()
        if u.path == "/v1beta/models":
            if self.headers.get("x-goog-api-key") != "test-gemini-key": return self._send(403, {"error": {"message": "bad key"}})
            return self._send(200, {"models": [{"name": f"models/{n}", "supportedGenerationMethods": ["generateContent"]} for n in
                                               ("gemini-2.5-flash", "gemini-2.5-flash-preview-tts", "gemini-2.5-pro-preview-tts",
                                                "gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts")]})
        if u.path.startswith("/fpt/"):
            with LOCK: FPT_HITS[u.path] = FPT_HITS.get(u.path, 0) + 1; hits = FPT_HITS[u.path]
            if hits < 2: return self._send(404, b"not ready", "text/plain")   # file bất đồng bộ: lần đầu chưa có
            return self._send(200, open(MP3, "rb").read(), "audio/mpeg")
        if u.path == "/videos/search":
            if self.headers.get("Authorization") != "test-pexels-key": return self._send(401, {"error": "unauthorized"})
            base = f"http://127.0.0.1:{self.server.server_port}/files"
            return self._send(200, {"page": 1, "per_page": 15, "total_results": 3, "videos": [
                {"id": 1001, "url": "https://www.pexels.com/video/1001/", "duration": 8, "width": 2160, "height": 3840,
                 "user": {"name": "Tác Giả A", "url": "https://www.pexels.com/@a"},
                 "video_files": [{"quality": "uhd", "file_type": "video/mp4", "width": 2160, "height": 3840, "link": f"{base}/uhd.mp4"},
                                 {"quality": "hd", "file_type": "video/mp4", "width": 1080, "height": 1920, "link": f"{base}/hd-1001.mp4"},
                                 {"quality": "sd", "file_type": "video/mp4", "width": 540, "height": 960, "link": f"{base}/sd.mp4"}]},
                {"id": 1002, "url": "https://www.pexels.com/video/1002/", "duration": 2, "width": 1080, "height": 1920,
                 "user": {"name": "B"}, "video_files": [{"file_type": "video/mp4", "width": 1080, "height": 1920, "link": f"{base}/short.mp4"}]},
                {"id": 1003, "url": "https://www.pexels.com/video/1003/", "duration": 12, "width": 1920, "height": 1080,
                 "user": {"name": "C"}, "video_files": [{"file_type": "video/mp4", "width": 1920, "height": 1080, "link": f"{base}/land.mp4"}]},
            ]})
        if u.path == "/api/videos/":
            if q.get("key", [""])[0] != "test-pixabay-key": return self._send(400, b"[ERROR 400] Invalid or missing API key", "text/plain")
            base = f"http://127.0.0.1:{self.server.server_port}/files"
            return self._send(200, {"total": 1, "totalHits": 1, "hits": [
                {"id": 2001, "pageURL": "https://pixabay.com/videos/id-2001/", "duration": 9, "user": "nguoi_b",
                 "videos": {"large": {"url": f"{base}/px-large.mp4", "width": 2160, "height": 3840},
                            "medium": {"url": f"{base}/px-2001.mp4", "width": 1080, "height": 1920},
                            "small": {"url": f"{base}/px-small.mp4", "width": 720, "height": 1280}}}]})
        if u.path.startswith("/files/"):
            return self._send(200, open(MP4, "rb").read(), "video/mp4")
        self._send(404, {"error": {"message": "not found"}})

    def do_POST(self):
        u = urlparse(self.path); raw = self._body()
        if u.path.startswith("/v1beta/models/") and u.path.endswith(":generateContent"):
            self._log(u.path.split("/")[-1])
            if self.headers.get("x-goog-api-key") != "test-gemini-key": return self._send(403, {"error": {"message": "API key not valid"}})
            model = u.path.split("/")[-1].split(":")[0]
            j = json.loads(raw)
            with LOCK, open(BODIES, "a") as f: f.write(json.dumps({"model": model, "body": j}, ensure_ascii=False) + "\n")
            if model == "quota-model": return self._send(429, QUOTA_DAY)
            if model not in TTS_OK: return self._send(404, {"error": {"message": "model not found"}})
            gc = j.get("generationConfig", {})
            if gc.get("responseModalities") != ["AUDIO"] or not gc["speechConfig"]["voiceConfig"]["prebuiltVoiceConfig"].get("voiceName"):
                return self._send(400, {"error": {"message": "bad request body"}})
            data = base64.b64encode(pcm(24000, 1.0)).decode()
            return self._send(200, {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "audio/L16;codec=pcm;rate=24000", "data": data}}]},
                                                    "finishReason": "STOP"}]})
        if u.path == "/v1/text:synthesize":
            self._log()
            if self.headers.get("x-goog-api-key") != "test-chirp-key": return self._send(403, {"error": {"message": "API key not valid"}})
            j = json.loads(raw)
            if "Chirp3-HD" not in j["voice"]["name"] or j["audioConfig"]["audioEncoding"] != "LINEAR16":
                return self._send(400, {"error": {"message": "bad voice"}})
            return self._send(200, {"audioContent": base64.b64encode(wav_bytes(48000, 0.8)).decode()})
        if u.path == "/hmi/tts/v5":
            self._log(self.headers.get("voice", ""))
            if self.headers.get("api_key") != "test-fpt-key": return self._send(401, {"error": 1, "message": "invalid key"})
            if len(raw.decode("utf-8")) < 3: return self._send(200, {"error": 1, "message": "text too short"})
            return self._send(200, {"error": 0, "async": f"http://127.0.0.1:{self.server.server_port}/fpt/{abs(hash(raw)) % 10**8}.mp3",
                                    "request_id": "req-1", "message": "ok"})
        if u.path.startswith("/v1/text-to-speech/"):
            self._log()
            if self.headers.get("xi-api-key") != "test-elevenlabs-key": return self._send(401, {"detail": {"status": "invalid_api_key"}})
            if not json.loads(raw).get("text"): return self._send(422, {"detail": "text required"})
            return self._send(200, open(MP3, "rb").read(), "audio/mpeg")
        self._log("404"); self._send(404, {"error": {"message": "not found"}})

srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
with open(PORT_FILE + ".tmp", "w") as f: f.write(str(srv.server_port))
os.replace(PORT_FILE + ".tmp", PORT_FILE)
srv.serve_forever()
