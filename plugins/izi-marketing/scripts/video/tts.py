#!/usr/bin/env python3
"""tts.py — giọng đọc nhiều engine (miễn phí trước): Gemini TTS → Google Chirp 3 HD → FPT.AI (vi) → ElevenLabs → edge-tts (dự phòng).

Dùng:
  python3 mkt/bin/video/tts.py --text "Bảy giờ năm chín, chạy vào quán." --lang vi --out a.wav \
      [--engine auto|gemini|chirp|fpt|elevenlabs|edge] [--voice <tên>] [--style "<thẻ diễn xuất tiếng Anh>"] [--rate 1.0] \
      [--model <id>] [--fallback-model <id>]
  → stdout một dòng JSON:
  {"engine":"gemini","voice":"Aoede","duration":2.41,"model":"gemini-3.8-flash-tts","fallback":false,"tried":["gemini"],"out":"a.wav"}

  python3 mkt/bin/video/tts.py --list --lang vi            # engine nào dùng được (có khoá/hỗ trợ ngôn ngữ) + giọng gợi ý, JSON
  python3 mkt/bin/video/tts.py --usage [--model <id>]      # hạn mức ngày đã dùng của khoá Gemini hiện tại, JSON, exit 0
  → {"day":"2026-12-06","tz":"America/Los_Angeles","reset_at":"<ISO giờ máy>","models":{"<model>":{"used":87,"limit":100}}}

- auto = thứ tự ENGINES; bỏ engine thiếu khoá / không hỗ trợ ngôn ngữ (FPT chỉ vi). Engine lỗi (mạng/quota/4xx) → thử engine kế,
  ghi vào "tried" (lý do lỗi ở "errors"). Đến edge → "fallback": true.
- --voice: một tên (chỉ áp cho engine hợp với tên đó, engine khác dùng giọng mặc định) hoặc nhiều cặp "gemini:Aoede,edge:vi-VN-HoaiMyNeural".
- --style: với Gemini thành thẻ inline "[<style>] " đặt đầu câu (khi câu chưa mở bằng "["); style có ký tự ngoài ASCII thì bỏ, JSON thêm
  "warnings": ["style_non_english_dropped"]. Tốt nhất ghi thẻ thẳng trong --text, vd "[teasing, tired] Câu thoại.". Engine khác bỏ qua style.
- --model (chỉ Gemini): model cho lần gọi này. Thứ tự: --model > env/.env GEMINI_TTS_MODEL > dò ListModels (nhớ 7 ngày). Khoá cache chứa model thực dùng.
- Hạn mức ngày (Gemini): mỗi request generateContent thành công được đếm vào $IZI_CACHE_DIR/tts-usage.json theo (sha256(khoá)[:8], model,
  ngày giờ America/Los_Angeles — Google reset 0:00 PT = 15:00 giờ VN). Trần = GEMINI_TTS_DAILY_LIMIT (mặc định 100). Đếm ≥ trần, hoặc HTTP 429
  theo ngày (PerDay) → "quota_day": không gửi request, không chờ. 429 theo phút vẫn chờ rồi thử lại.
  quota_day không có --fallback-model → exit 4, stdout {"error":"quota_day","model":…,"used":…,"limit":…,"reset_at":…,"tried":["gemini"]}.
  --fallback-model <id>: chỉ khi model chính quota_day mới đọc lại đúng câu đó bằng model này; JSON thêm "model": <model phụ>,
  "model_fallback": true. Không có env tự lùi. Ở --engine auto (make-reel) quota_day lùi sang engine kế như lỗi khác (ghi vào "errors").
- Mọi engine ra WAV 48kHz mono 16-bit, đã cắt lặng đầu/cuối; --rate (0.9–1.1) áp bằng atempo.
- Khoá đọc từ env, không có thì từ .env ở thư mục hiện tại hoặc thư mục cha gần nhất (dòng KEY=value). Không bao giờ in giá trị khoá.
- Kết quả cache theo (engine, giọng, rate, ngôn ngữ, câu gửi đi, model) ở ~/.cache/izi-mkt/tts/ (đổi bằng env IZI_CACHE_DIR) để khỏi tốn quota khi dựng lại.
- Exit: 0 ok · 1 mọi engine lỗi · 2 sai tham số · 3 chọn engine cụ thể mà thiếu khoá · 4 hết hạn mức ngày (quota_day).
Env phụ: GEMINI_TTS_MODEL, GEMINI_TTS_DAILY_LIMIT, ELEVENLABS_MODEL (mặc định eleven_v3), ELEVENLABS_VOICE_ID, IZI_TTS_DISABLE=edge,… (tắt engine);
IZI_TTS_ORDER=gemini,chirp,elevenlabs (thứ tự riêng của auto, engine không có trong danh sách thì không dùng) — đọc từ env hoặc .env;
IZI_TTS_NOCACHE=1 (bỏ cache); IZI_*_BASE để trỏ API sang máy giả lập khi test.
Python: synth_one / synthesize giữ nguyên tham số vị trí cũ; model=, fallback_model= là tham số keyword-only.
"""
import argparse, base64, datetime, hashlib, json, os, re, shutil, struct, subprocess, sys, tempfile, time, urllib.error, urllib.request, wave

# Thứ tự engine của auto (SPEC §1.2) — sửa được.
ENGINES = ["gemini", "chirp", "fpt", "elevenlabs", "edge"]
KEYS = {"gemini": "GEMINI_API_KEY", "chirp": "GOOGLE_TTS_API_KEY", "fpt": "FPT_TTS_API_KEY", "elevenlabs": "ELEVENLABS_API_KEY", "edge": None}
LANGS = {"vi": "vi-VN", "ko": "ko-KR", "en": "en-US", "ja": "ja-JP", "hi": "hi-IN"}
ENGINE_LANGS = {"gemini": set(LANGS), "chirp": set(LANGS), "fpt": {"vi"}, "elevenlabs": set(LANGS), "edge": set(LANGS)}

# Giọng theo ngôn ngữ — phần tử đầu là mặc định; voice-test.sh nghe thử 2 giọng đầu. Sửa ở đây để đổi giọng thương hiệu.
GEMINI_NAMES = ["Zephyr", "Puck", "Charon", "Kore", "Fenrir", "Leda", "Orus", "Aoede", "Callirrhoe", "Autonoe", "Enceladus", "Iapetus",
                "Umbriel", "Algieba", "Despina", "Erinome", "Algenib", "Rasalgethi", "Laomedeia", "Achernar", "Alnilam", "Schedar",
                "Gacrux", "Pulcherrima", "Achird", "Zubenelgenubi", "Vindemiatrix", "Sadachbia", "Sadaltager", "Sulafat"]
VOICES = {
    "gemini": {"vi": ["Aoede", "Puck"], "ko": ["Kore", "Charon"], "en": ["Achird", "Leda"], "ja": ["Leda", "Puck"], "hi": ["Kore", "Puck"]},
    # Chirp 3 HD dùng chung tên giọng với Gemini → lùi engine vẫn giữ đúng giọng thương hiệu.
    "chirp": {"vi": ["vi-VN-Chirp3-HD-Aoede", "vi-VN-Chirp3-HD-Puck"], "ko": ["ko-KR-Chirp3-HD-Kore", "ko-KR-Chirp3-HD-Charon"],
              "en": ["en-US-Chirp3-HD-Achird", "en-US-Chirp3-HD-Leda"], "ja": ["ja-JP-Chirp3-HD-Leda", "ja-JP-Chirp3-HD-Puck"],
              "hi": ["hi-IN-Chirp3-HD-Kore", "hi-IN-Chirp3-HD-Puck"]},
    "fpt": {"vi": ["banmai", "leminh", "lannhi", "linhsan", "thuminh", "myan", "giahuy"]},
    # ElevenLabs: voice_id (giọng premade đa ngôn ngữ); đổi bằng env ELEVENLABS_VOICE_ID hoặc --voice.
    "elevenlabs": {l: ["21m00Tcm4TlvDq8ikWAM", "pNInz6obpgDQGcFmaJgB"] for l in LANGS},
    "edge": {"vi": ["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"], "ko": ["ko-KR-SunHiNeural", "ko-KR-InJoonNeural"],
             "en": ["en-US-AriaNeural", "en-US-GuyNeural"], "ja": ["ja-JP-NanamiNeural", "ja-JP-KeitaNeural"],
             "hi": ["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"]},
}

BASE = {
    "gemini": os.environ.get("IZI_GEMINI_BASE", "https://generativelanguage.googleapis.com"),
    "chirp": os.environ.get("IZI_CHIRP_BASE", "https://texttospeech.googleapis.com"),
    "fpt": os.environ.get("IZI_FPT_BASE", "https://api.fpt.ai"),
    "elevenlabs": os.environ.get("IZI_ELEVEN_BASE", "https://api.elevenlabs.io"),
}
UA = "izi-mkt-tts/1.0"
CACHE = os.path.join(os.environ.get("IZI_CACHE_DIR") or os.path.expanduser("~/.cache/izi-mkt"))


class TTSError(Exception):
    pass


class QuotaDay(TTSError):
    """Hết hạn mức ngày của một model Gemini (đếm ≥ trần hoặc 429 PerDay)."""
    def __init__(self, model, used, limit):
        super().__init__(f"quota_day: {model} đã dùng {used}/{limit} hôm nay (giờ PT), mở lại {reset_at()}")
        self.model, self.used, self.limit = model, used, limit


# ---------- khoá ----------
_dotenv = None
def _load_dotenv():
    global _dotenv
    if _dotenv is not None: return _dotenv
    _dotenv = {}
    d = os.path.abspath(os.getcwd())
    while True:
        p = os.path.join(d, ".env")
        if os.path.isfile(p):
            try:
                for line in open(p, encoding="utf-8", errors="ignore"):
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line: continue
                    k, v = line.split("=", 1); k = k.strip()
                    if k.startswith("export "): k = k[7:].strip()
                    _dotenv[k] = v.strip().strip('"').strip("'")
            except OSError:
                pass
            break
        nd = os.path.dirname(d)
        if nd == d: break
        d = nd
    return _dotenv

def get_key(name):
    if not name: return None
    v = os.environ.get(name) or _load_dotenv().get(name)
    return v or None


# ---------- tiện ích ----------
def _secret_free(msg):
    """Xoá mọi giá trị khoá khỏi chuỗi lỗi trước khi in."""
    msg = str(msg)
    for k in KEYS.values():
        v = get_key(k)
        if v and len(v) > 4: msg = msg.replace(v, "***")
    return re.sub(r"([?&]key=)[^&\s]+", r"\1***", msg)

def http(method, url, headers=None, body=None, timeout=60):
    """Trả (status, bytes, headers). Lỗi HTTP không ném — trả status để engine tự quyết."""
    h = {"User-Agent": UA}; h.update(headers or {})
    data = body if (body is None or isinstance(body, bytes)) else json.dumps(body).encode("utf-8")
    if data is not None and isinstance(body, (dict, list)): h.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read() or b"", dict(e.headers or {})
    except Exception as e:  # mạng, DNS, timeout
        raise TTSError(_secret_free(f"lỗi mạng: {type(e).__name__}: {getattr(e, 'reason', e)}"))

def _err_text(status, raw):
    try:
        j = json.loads(raw.decode("utf-8", "ignore"))
        m = (j.get("error") or {}).get("message") if isinstance(j.get("error"), dict) else None
        m = m or j.get("message") or (j.get("detail") if isinstance(j.get("detail"), str) else json.dumps(j.get("detail", j))[:200])
    except Exception:
        m = raw[:200].decode("utf-8", "ignore")
    return _secret_free(f"HTTP {status}: {str(m)[:240]}")

def _retry_delay(status, raw, headers):
    """Gemini/Google 429: lấy retryDelay (vd "37s") hoặc Retry-After."""
    if status != 429: return None
    ra = (headers or {}).get("Retry-After") or (headers or {}).get("retry-after")
    if ra and str(ra).isdigit(): return float(ra)
    m = re.search(rb'"retryDelay"\s*:\s*"([\d.]+)s"', raw or b"")
    return float(m.group(1)) if m else 20.0

def ffmpeg_normalize(src, out, rate=1.0):
    """→ WAV 48kHz mono s16, cắt lặng đầu/cuối, atempo theo rate (kẹp 0.9–1.1)."""
    r = max(0.9, min(1.1, float(rate or 1.0)))
    trim = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05"
    af = f"{trim},areverse,{trim},areverse"
    if abs(r - 1.0) > 1e-3: af += f",atempo={r:.3f}"
    p = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", af,
                        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", out], capture_output=True, text=True)
    if p.returncode != 0 or not os.path.exists(out):
        raise TTSError("ffmpeg không chuẩn hoá được audio: " + p.stderr[-300:])
    d = wav_duration(out)
    if d < 0.05: raise TTSError("audio trả về rỗng/lặng")
    return d

def wav_duration(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())

def pcm_to_wav(pcm, path, rate=24000, ch=1, width=2):
    with wave.open(path, "wb") as w:
        w.setnchannels(ch); w.setsampwidth(width); w.setframerate(rate); w.writeframes(pcm)


# ---------- chọn giọng ----------
# Giới tính giọng (f/m) — make-reel dùng để xen kẽ nam/nữ khi hai vai không chỉ định giọng cho engine đang dùng.
GENDER = {**{n: "f" for n in ("Zephyr", "Kore", "Leda", "Aoede", "Callirrhoe", "Autonoe", "Despina", "Erinome", "Laomedeia",
                              "Achernar", "Gacrux", "Pulcherrima", "Vindemiatrix", "Sulafat")},
          **{n: "m" for n in ("Puck", "Charon", "Fenrir", "Orus", "Enceladus", "Iapetus", "Umbriel", "Algieba", "Algenib",
                              "Rasalgethi", "Alnilam", "Schedar", "Achird", "Zubenelgenubi", "Sadachbia", "Sadaltager")},
          "banmai": "f", "lannhi": "f", "linhsan": "f", "thuminh": "f", "myan": "f", "leminh": "m", "giahuy": "m",
          "21m00Tcm4TlvDq8ikWAM": "f", "pNInz6obpgDQGcFmaJgB": "m",
          **{v: ("f" if k == 0 else "m") for vs in VOICES["edge"].values() for k, v in enumerate(vs)}}

def voice_match(engine, lang, voice):
    """Như voice_for nhưng trả None khi tên không hợp với engine (thay vì giọng mặc định)."""
    if not voice: return None
    if ":" in voice and voice.split(":", 1)[0].strip() in ENGINES:
        for part in voice.split(","):
            if ":" in part:
                e, v = part.split(":", 1)
                if e.strip() == engine and v.strip(): return v.strip()
        return None
    v = voice.strip()
    if engine == "gemini": return v if v in GEMINI_NAMES else None
    if engine == "chirp":
        if "Chirp3-HD" in v: return v
        return f"{LANGS[lang]}-Chirp3-HD-{v}" if v in GEMINI_NAMES else None
    if engine == "fpt": return v.lower() if v.lower() in VOICES["fpt"]["vi"] else None
    if engine == "elevenlabs": return v if re.fullmatch(r"[A-Za-z0-9]{16,32}", v) and not v.endswith("Neural") else None
    if engine == "edge": return v if v.endswith("Neural") else None
    return None

def voice_for(engine, lang, voice):
    """voice có thể là "" | tên | "engine:tên,engine:tên". Trả tên giọng hợp với engine (hoặc mặc định)."""
    default = (VOICES.get(engine, {}).get(lang) or [""])[0]
    if engine == "elevenlabs": default = os.environ.get("ELEVENLABS_VOICE_ID") or get_key("ELEVENLABS_VOICE_ID") or default
    return voice_match(engine, lang, voice) or default

def gender_of(engine, voice):
    """'f' | 'm' | None (không rõ)."""
    v = voice or ""
    if engine == "chirp" and "Chirp3-HD-" in v: v = v.split("Chirp3-HD-", 1)[1]
    return GENDER.get(v)

def voice_pool(engine, lang):
    """Mọi giọng chọn được cho engine + ngôn ngữ, giọng gợi ý (VOICES) đứng trước."""
    base = list(VOICES.get(engine, {}).get(lang) or [])
    if engine in ("gemini", "chirp"):
        names = base if engine == "gemini" else [b.split("Chirp3-HD-", 1)[1] for b in base]
        names += [n for n in GEMINI_NAMES if n not in names]
        return names if engine == "gemini" else [f"{LANGS[lang]}-Chirp3-HD-{n}" for n in names]
    return base


# ---------- hạn mức ngày Gemini ----------
PT_TZ = "America/Los_Angeles"

def pt_now():
    """Giờ hiện tại theo America/Los_Angeles (Google reset hạn mức lúc 0:00 PT)."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo(PT_TZ))
    except Exception:  # không có tzdata: tự tính giờ mùa hè Mỹ (Chủ nhật thứ 2 tháng 3 → Chủ nhật đầu tháng 11, 2:00)
        utc = datetime.timezone.utc; u = datetime.datetime.now(utc)
        def sunday(month, k):
            d = datetime.datetime(u.year, month, 1, tzinfo=utc); d += datetime.timedelta(days=(6 - d.weekday()) % 7)
            return d + datetime.timedelta(weeks=k - 1)
        dst = sunday(3, 2) + datetime.timedelta(hours=10) <= u < sunday(11, 1) + datetime.timedelta(hours=9)
        return u.astimezone(datetime.timezone(datetime.timedelta(hours=-7 if dst else -8)))

def reset_at():
    """0:00 PT ngày mai, đổi sang giờ máy (ISO)."""
    p = pt_now(); nxt = (p + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    try:
        from zoneinfo import ZoneInfo
        nxt = nxt.replace(tzinfo=ZoneInfo(PT_TZ))
    except Exception:
        pass
    return nxt.astimezone().isoformat(timespec="seconds")

def daily_limit():
    try: return int(os.environ.get("GEMINI_TTS_DAILY_LIMIT") or get_key("GEMINI_TTS_DAILY_LIMIT") or 100)
    except ValueError: return 100

def _key_hash(key):
    return hashlib.sha256((key or "").encode()).hexdigest()[:8]

def _usage(update=None):
    """Đọc (và sửa nguyên tử nếu có update(dict)) $IZI_CACHE_DIR/tts-usage.json: {"<khoá băm>|<model>|<ngày PT>": số request}."""
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "tts-usage.json")
    lk = open(os.path.join(CACHE, "tts-usage.lock"), "a+")
    try:
        try:
            import fcntl; fcntl.flock(lk, fcntl.LOCK_EX)
        except Exception:
            pass
        try: data = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError): data = {}
        if update:
            today = pt_now().date(); keep = {str(today), str(today - datetime.timedelta(days=1))}
            data = {k: v for k, v in data.items() if k.rsplit("|", 1)[-1] in keep}
            update(data)
            tmp = path + ".tmp%d" % os.getpid()
            with open(tmp, "w", encoding="utf-8") as f: json.dump(data, f, indent=1)
            os.replace(tmp, path)
        return data
    finally:
        lk.close()

def _ukey(key, model):
    return f"{_key_hash(key)}|{model}|{pt_now().date()}"

def usage_get(key, model):
    return int(_usage().get(_ukey(key, model), 0))

def usage_add(key, model, n=1, set_to=None):
    k = _ukey(key, model)
    def up(d): d[k] = int(set_to) if set_to is not None else int(d.get(k, 0)) + n
    _usage(up)

def usage_report(model=None):
    key = get_key(KEYS["gemini"]) or ""
    kh, day, lim = _key_hash(key), str(pt_now().date()), daily_limit()
    models = {}
    for k, v in _usage().items():
        h, m, d = k.split("|", 2) if k.count("|") >= 2 else ("", "", "")
        if h == kh and d == day and (not model or m == model): models[m] = {"used": int(v), "limit": lim}
    if model and model not in models: models[model] = {"used": 0, "limit": lim}
    return {"day": day, "tz": PT_TZ, "reset_at": reset_at(), "models": models}

def _is_per_day(raw):
    return re.search(rb"PerDay|per[ _-]?day", raw or b"", re.I) is not None


# ---------- engine ----------
def _gemini_model(key, override=None):
    if override: return override
    m = os.environ.get("GEMINI_TTS_MODEL") or get_key("GEMINI_TTS_MODEL")
    if m: return m
    cf = os.path.join(CACHE, "gemini-tts-model")
    try:
        if os.path.exists(cf) and time.time() - os.path.getmtime(cf) < 7 * 86400:
            v = open(cf).read().strip()
            if v: return v
    except OSError:
        pass
    st, raw, _ = http("GET", f"{BASE['gemini']}/v1beta/models?pageSize=1000", {"x-goog-api-key": key}, timeout=30)
    if st != 200: raise TTSError("ListModels " + _err_text(st, raw))
    models = json.loads(raw.decode("utf-8")).get("models", [])
    cands = []
    for mm in models:
        name = mm.get("name", "").split("/")[-1]
        meth = mm.get("supportedGenerationMethods")
        if "tts" not in name.lower() or (meth and "generateContent" not in meth): continue
        mv = re.search(r"(\d+(?:\.\d+)*)", name); ver = tuple(int(x) for x in mv.group(1).split(".")) if mv else (0,)
        kind = 2 if ("flash" in name and "lite" not in name) else 1 if "lite" in name else 0
        cands.append((ver, kind, "preview" not in name, name))
    if not cands: raise TTSError("ListModels không có model nào có 'tts' trong tên")
    best = sorted(cands)[-1][3]
    try:
        os.makedirs(CACHE, exist_ok=True); open(cf, "w").write(best)
    except OSError:
        pass
    return best

def gemini_text(text, style):
    """Style → thẻ inline đầu câu (Gemini). Trả (câu gửi đi, warnings)."""
    style = (style or "").strip()
    if not style: return text, []
    if not style.isascii(): return text, ["style_non_english_dropped"]
    if text.lstrip().startswith("["): return text, []
    return f"[{style}] {text}", []

def _gemini(text, lang, voice, style, out_raw, model=None):
    """text đã có thẻ inline (style xử lý ở synth_one). model = model thực dùng."""
    key = get_key(KEYS["gemini"])
    explicit = bool(model)
    model = _gemini_model(key, model)
    lim = daily_limit(); used = usage_get(key, model)
    if used >= lim: raise QuotaDay(model, used, lim)
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    url = f"{BASE['gemini']}/v1beta/models/{model}:generateContent"
    for attempt in range(3):
        st, raw, hd = http("POST", url, {"x-goog-api-key": key}, body, timeout=120)
        if st == 429 and _is_per_day(raw):  # hết hạn mức ngày: không chờ, đặt bộ đếm = trần
            usage_add(key, model, set_to=max(lim, used)); raise QuotaDay(model, max(lim, used), lim)
        d = _retry_delay(st, raw, hd)
        if d is not None and d <= 60 and attempt < 2:
            sys.stderr.write(f"gemini: quota (429), đợi {d:.0f}s rồi thử lại\n"); time.sleep(d + 1); continue
        break
    if st == 200: usage_add(key, model)
    if st in (400, 404) and not explicit and not os.environ.get("GEMINI_TTS_MODEL"):
        try: os.remove(os.path.join(CACHE, "gemini-tts-model"))  # model cũ có thể đã bị gỡ — lần sau dò lại
        except OSError: pass
    if st != 200: raise TTSError(_err_text(st, raw))
    j = json.loads(raw.decode("utf-8"))
    try:
        part = next(p for c in j.get("candidates", []) for p in (c.get("content") or {}).get("parts", []) if p.get("inlineData"))
    except StopIteration:
        raise TTSError("phản hồi không có inlineData audio (finishReason: %s)" % (j.get("candidates") or [{}])[0].get("finishReason"))
    data = base64.b64decode(part["inlineData"]["data"]); mime = part["inlineData"].get("mimeType", "")
    if data[:4] == b"RIFF":
        open(out_raw, "wb").write(data)
    else:  # PCM 16-bit LE, mặc định 24kHz mono — đọc rate trong mimeType nếu có
        m = re.search(r"rate=(\d+)", mime)
        pcm_to_wav(data, out_raw, rate=int(m.group(1)) if m else 24000)
    return model

def _chirp(text, lang, voice, style, out_raw):
    key = get_key(KEYS["chirp"])
    body = {"input": {"text": text}, "voice": {"languageCode": LANGS[lang], "name": voice},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 48000}}
    # Khoá gửi qua header x-goog-api-key (tương đương ?key=) để không lộ trong log/URL.
    st, raw, _ = http("POST", f"{BASE['chirp']}/v1/text:synthesize", {"x-goog-api-key": key}, body)
    if st != 200: raise TTSError(_err_text(st, raw))
    ac = json.loads(raw.decode("utf-8")).get("audioContent")
    if not ac: raise TTSError("phản hồi không có audioContent")
    data = base64.b64decode(ac)
    if data[:4] == b"RIFF": open(out_raw, "wb").write(data)
    else: pcm_to_wav(data, out_raw, rate=48000)

def _fpt(text, lang, voice, style, out_raw):
    key = get_key(KEYS["fpt"])
    if len(text.strip()) < 3: text = text.strip() + "..."
    st, raw, _ = http("POST", f"{BASE['fpt']}/hmi/tts/v5", {"api_key": key, "voice": voice, "speed": "0", "format": "mp3",
                                                            "Content-Type": "text/plain; charset=utf-8"}, text.encode("utf-8"))
    if st != 200: raise TTSError(_err_text(st, raw))
    j = json.loads(raw.decode("utf-8"))
    if str(j.get("error", 1)) != "0" or not j.get("async"): raise TTSError(_secret_free(f"FPT lỗi: {str(j.get('message'))[:200]}"))
    url = j["async"]
    for d in (1, 1, 1, 1, 2, 2, 2, 3, 3, 3):  # file sinh bất đồng bộ — đợi tới khi URL sẵn sàng (≤10 lần)
        time.sleep(d)
        st, data, _ = http("GET", url, timeout=60)
        if st == 200 and len(data) > 512:
            open(out_raw, "wb").write(data); return
    raise TTSError("FPT: file audio chưa sẵn sàng sau 10 lần thử")

def _elevenlabs(text, lang, voice, style, out_raw):
    key = get_key(KEYS["elevenlabs"])
    model = os.environ.get("ELEVENLABS_MODEL") or get_key("ELEVENLABS_MODEL") or "eleven_v3"
    body = {"text": text, "model_id": model}
    if "multilingual_v2" not in model: body["language_code"] = lang
    st, raw, _ = http("POST", f"{BASE['elevenlabs']}/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
                      {"xi-api-key": key, "Accept": "audio/mpeg"}, body, timeout=120)
    if st != 200: raise TTSError(_err_text(st, raw))
    if len(raw) < 512: raise TTSError("ElevenLabs trả audio rỗng")
    open(out_raw, "wb").write(raw)

def _edge(text, lang, voice, style, out_raw):
    exe = shutil.which("edge-tts")
    base = [exe] if exe else [sys.executable, "-m", "edge_tts"]
    # rate mặc định +0% (không tăng tốc); --rate áp sau bằng atempo.
    for attempt in range(3):  # dịch vụ edge hay đóng kết nối tạm thời — thử lại 2 lần
        p = subprocess.run(base + ["--voice", voice, "--rate", "+0%", "--text", text, "--write-media", out_raw],
                           capture_output=True, text=True, timeout=120)
        if p.returncode == 0 and os.path.exists(out_raw) and os.path.getsize(out_raw) > 0: return
        if attempt < 2: time.sleep(1.5 * (attempt + 1))
    if p.returncode != 0 or not os.path.exists(out_raw) or os.path.getsize(out_raw) == 0:
        tail = (p.stderr or "").strip().splitlines()[-1:] or ["?"]
        raise TTSError("edge-tts lỗi: " + tail[0][:200] + ("" if (exe or _has_edge_module()) else " (cài: pip3 install edge-tts)"))

def _has_edge_module():
    try:
        import importlib.util
        return importlib.util.find_spec("edge_tts") is not None
    except Exception:
        return False

IMPL = {"gemini": _gemini, "chirp": _chirp, "fpt": _fpt, "elevenlabs": _elevenlabs, "edge": _edge}


def engine_status(engine, lang):
    """(dùng được?, lý do nếu không)."""
    if engine in [x.strip() for x in (get_key("IZI_TTS_DISABLE") or "").split(",")]: return False, "tắt bằng IZI_TTS_DISABLE"
    if lang not in ENGINE_LANGS[engine]: return False, f"không hỗ trợ ngôn ngữ {lang}"
    if KEYS[engine] and not get_key(KEYS[engine]): return False, f"thiếu {KEYS[engine]}"
    if engine == "edge" and not (shutil.which("edge-tts") or _has_edge_module()): return False, "chưa cài edge-tts (pip3 install edge-tts)"
    return True, ""

def plan(lang, engine="auto"):
    """Danh sách engine sẽ thử theo thứ tự cho yêu cầu này."""
    if engine and engine != "auto": return [engine]
    order = [x.strip() for x in (get_key("IZI_TTS_ORDER") or "").split(",") if x.strip() in ENGINES] or ENGINES
    return [e for e in order if engine_status(e, lang)[0]]

def _synth_cached(engine, text, lang, out, v, style, rate, model):
    """Một lần đọc (một engine, một model) có cache. model chỉ dùng cho gemini (model thực dùng, nằm trong khoá cache)."""
    h = hashlib.sha1(json.dumps([engine, v, "", round(float(rate or 1), 3), lang, text, model or ""], ensure_ascii=False).encode()).hexdigest()
    cdir = os.path.join(CACHE, "tts"); cw = os.path.join(cdir, h + ".wav")
    if os.path.exists(cw) and os.path.getsize(cw) > 100 and not os.environ.get("IZI_TTS_NOCACHE"):
        shutil.copy(cw, out)
        r = {"engine": engine, "voice": v, "duration": round(wav_duration(out), 3), "cached": True}
        if model: r["model"] = model
        return r
    tmp = tempfile.mkdtemp(prefix="tts-")
    try:
        raw = os.path.join(tmp, "raw." + ("mp3" if engine in ("fpt", "elevenlabs", "edge") else "wav"))
        extra = IMPL[engine](text, lang, v, style, raw, model) if engine == "gemini" else IMPL[engine](text, lang, v, style, raw)
        dur = ffmpeg_normalize(raw, out, rate)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    try:
        os.makedirs(cdir, exist_ok=True); shutil.copy(out, cw)
    except OSError:
        pass
    r = {"engine": engine, "voice": v, "duration": round(dur, 3), "cached": False}
    if engine == "gemini" and (extra or model): r["model"] = extra or model
    return r

def synth_one(engine, text, lang, out, voice="", style="", rate=1.0, *, model=None, fallback_model=None):
    """Đọc bằng đúng một engine → out (WAV 48k mono). Trả dict; lỗi → TTSError (hết hạn mức ngày: QuotaDay). Có cache.
    Gemini: style → thẻ inline; model= chọn model (mặc định GEMINI_TTS_MODEL / ListModels); fallback_model= chỉ dùng khi model chính quota_day."""
    ok, why = engine_status(engine, lang)
    if not ok: raise TTSError(why)
    v = voice_for(engine, lang, voice)
    if engine != "gemini":
        return _synth_cached(engine, text, lang, out, v, style, rate, None)
    send, warnings = gemini_text(text, style)
    m = _gemini_model(get_key(KEYS["gemini"]), model)
    try:
        r = _synth_cached(engine, send, lang, out, v, "", rate, m)
    except QuotaDay:
        if not fallback_model or fallback_model == m: raise
        sys.stderr.write(f"tts: {m} hết hạn mức ngày — đọc câu này bằng model phụ {fallback_model}\n")
        r = _synth_cached(engine, send, lang, out, v, "", rate, fallback_model)
        r["model_fallback"] = True
    if warnings: r["warnings"] = warnings
    return r

def synthesize(text, lang, out, engine="auto", voice="", style="", rate=1.0, *, model=None, fallback_model=None):
    """auto: thử lần lượt; trả dict JSON của CLI. Không engine nào được → TTSError (kèm tried/errors).
    Chọn đúng engine gemini mà hết hạn mức ngày → QuotaDay (CLI exit 4); ở auto thì lùi sang engine kế."""
    tried, errors = [], {}
    for e in plan(lang, engine):
        tried.append(e)
        try:
            r = synth_one(e, text, lang, out, voice, style, rate, model=model, fallback_model=fallback_model)
            r.update({"fallback": e == "edge" and engine == "auto", "tried": tried, "out": out})
            if errors: r["errors"] = errors
            return r
        except TTSError as ex:
            if isinstance(ex, QuotaDay) and engine != "auto":
                ex.tried = tried; raise
            errors[e] = str(ex); sys.stderr.write(f"tts: {e} lỗi — {ex}\n")
    err = TTSError("không engine nào đọc được" + ("" if tried else " (không có engine khả dụng — thiếu khoá và chưa cài edge-tts)"))
    err.tried, err.errors = tried, errors
    raise err


def main():
    ap = argparse.ArgumentParser(description="Giọng đọc nhiều engine → WAV 48kHz mono.")
    ap.add_argument("--text"); ap.add_argument("--lang", default="vi", choices=sorted(LANGS)); ap.add_argument("--out")
    ap.add_argument("--engine", default="auto", choices=["auto"] + ENGINES)
    ap.add_argument("--voice", default=""); ap.add_argument("--style", default=""); ap.add_argument("--rate", type=float, default=1.0)
    ap.add_argument("--list", action="store_true", help="liệt kê engine + giọng gợi ý cho --lang (JSON)")
    ap.add_argument("--model", default=None, help="model Gemini cho lần gọi này (engine khác bỏ qua)")
    ap.add_argument("--fallback-model", default=None, help="model Gemini phụ, chỉ dùng khi model chính hết hạn mức ngày (chỉ cho tập đệm)")
    ap.add_argument("--usage", action="store_true", help="in hạn mức ngày đã dùng của khoá Gemini (JSON)")
    a = ap.parse_args()
    if a.usage:
        print(json.dumps(usage_report(a.model), ensure_ascii=False)); return 0
    if a.list:
        res = {}
        for e in ENGINES:
            ok, why = engine_status(e, a.lang)
            res[e] = {"available": ok, "reason": why, "voices": VOICES.get(e, {}).get(a.lang, [])}
        print(json.dumps(res, ensure_ascii=False)); return 0
    if not a.text or not a.out:
        ap.error("cần --text và --out")
    if a.engine != "auto":
        ok, why = engine_status(a.engine, a.lang)
        if not ok:
            print(json.dumps({"error": why, "engine": a.engine, "tried": []}, ensure_ascii=False))
            return 3 if why.startswith("thiếu") else 1
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    try:
        r = synthesize(a.text, a.lang, a.out, a.engine, a.voice, a.style, a.rate, model=a.model, fallback_model=a.fallback_model)
    except QuotaDay as ex:
        print(json.dumps({"error": "quota_day", "model": ex.model, "used": ex.used, "limit": ex.limit, "reset_at": reset_at(),
                          "tried": getattr(ex, "tried", ["gemini"])}, ensure_ascii=False))
        return 4
    except TTSError as ex:
        print(json.dumps({"error": str(ex), "tried": getattr(ex, "tried", []), "errors": getattr(ex, "errors", {})}, ensure_ascii=False))
        return 1
    print(json.dumps(r, ensure_ascii=False)); return 0


if __name__ == "__main__":
    sys.exit(main())
