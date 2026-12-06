#!/usr/bin/env python3
"""mock_gemini.py — máy giả lập Gemini image (Batch API + generateContent) cho tests/run.sh: không mạng, không khoá thật.

Dùng: python3 mock_gemini.py <port-file>   → ghi cổng vào <port-file>, chạy tới khi bị kill; nhật ký request ở <port-file>.log.
  POST /v1beta/models/<m>:batchGenerateContent  → {"name": "batches/b<k>"}; ghi lại key của từng request
  GET  /v1beta/batches/b<k>                     → done, inlinedResponses: mỗi key một PNG nhỏ
  POST /v1beta/models/<m>:generateContent       → một PNG nhỏ
Khoá đúng: header x-goog-api-key = test-gemini-key (sai → 403). Body phải có contents[].parts[] với text và generation_config.responseModalities.
"""
import base64, json, os, struct, sys, threading, zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT_FILE = sys.argv[1]
LOG = PORT_FILE + ".log"
LOCK = threading.Lock()
BATCHES = {}


def png(w=8, h=8, rgb=(0, 255, 0)):
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


IMG = base64.b64encode(png()).decode()


def ok_request(req):
    parts = (req.get("contents") or [{}])[0].get("parts") or []
    return any("text" in p for p in parts) and (req.get("generation_config") or req.get("generationConfig") or {}).get("responseModalities") == ["IMAGE"]


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, body):
        b = json.dumps(body).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)

    def _log(self, s):
        with LOCK, open(LOG, "a") as f: f.write(s + "\n")

    def _auth(self):
        if self.headers.get("x-goog-api-key") != "test-gemini-key":
            self._send(403, {"error": {"code": 403, "message": "API key not valid"}}); return False
        return True

    def do_POST(self):
        u = urlparse(self.path); n = int(self.headers.get("Content-Length") or 0); raw = self.rfile.read(n) if n else b""
        if not self._auth(): return
        j = json.loads(raw or b"{}")
        if u.path.endswith(":batchGenerateContent"):
            reqs = j["batch"]["input_config"]["requests"]["requests"]
            if not reqs or not all(ok_request(r["request"]) for r in reqs): return self._send(400, {"error": {"message": "bad batch body"}})
            with LOCK:
                k = f"batches/b{len(BATCHES) + 1}"; BATCHES[k] = [r["metadata"]["key"] for r in reqs]
            self._log(f"BATCH {k} {' '.join(BATCHES[k])}")
            return self._send(200, {"name": k, "metadata": {"state": "BATCH_STATE_PENDING"}})
        if u.path.endswith(":generateContent"):
            if not ok_request(j): return self._send(400, {"error": {"message": "bad body"}})
            self._log("STD " + u.path.split("/")[-1])
            return self._send(200, {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/png", "data": IMG}}]}}]})
        self._send(404, {"error": {"message": "not found"}})

    def do_GET(self):
        u = urlparse(self.path)
        if not self._auth(): return
        k = u.path[len("/v1beta/"):]
        if k in BATCHES:
            self._log(f"GET {k}")
            inl = [{"metadata": {"key": key}, "response": {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "image/png", "data": IMG}}]}}]}}
                   for key in BATCHES[k]]
            return self._send(200, {"name": k, "done": True, "metadata": {"state": "BATCH_STATE_SUCCEEDED"},
                                    "response": {"inlinedResponses": {"inlinedResponses": inl}}})
        self._send(404, {"error": {"message": "not found"}})


srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
with open(PORT_FILE + ".tmp", "w") as f: f.write(str(srv.server_port))
os.replace(PORT_FILE + ".tmp", PORT_FILE)
srv.serve_forever()
