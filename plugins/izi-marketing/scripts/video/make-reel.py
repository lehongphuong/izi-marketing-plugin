#!/usr/bin/env python3
"""make-reel.py — dựng video dọc kiểu người làm: cắt ≤2s, quay màn hình/b-roll/footage thật, phụ đề kiểu CapCut, giọng nhiều engine,
nhạc có ducking + loudnorm. Chỉ cần ffmpeg (không cần drawtext) + Pillow; giọng qua tts.py cùng thư mục.

Dùng:  python3 mkt/bin/video/make-reel.py reel.json out.mp4 [--dry-run] [--no-tts] [--hook-variants]
→ out.mp4, out.srt, out.txt (lời đọc), contact.png (1 khung/giây, lưới 6 cột rộng 1620px), render.json (siêu dữ liệu)
  --hook-variants: thêm out-h2.mp4, out-h3.mp4… (mỗi phần tử hooks[i] → out-h<i+2>.mp4, thay cảnh 1: chữ + lời, và hình nếu
                   hooks[i] có src/card…; phần sau dùng lại)
  --dry-run: không gọi TTS, không render — in kế hoạch cắt + thời lượng ước tính + flags dự kiến + vai/giọng từng cảnh
  --no-tts: audio im lặng theo ước lượng 14 ký tự/giây (ko/ja 8) — để test

reel.json (đường dẫn tương đối tính từ thư mục hiện tại, không thấy thì từ thư mục chứa reel.json):
{
  "lang": "vi",
  "size": [1080, 1920], "fps": 30,
  "voice": {"engine": "auto", "voice": "", "style": "nữ miền Nam, kể chuyện với bạn, tự nhiên, hơi cười", "rate": 1.0},
  "music": {"file": "mkt/assets/music/upbeat-01.mp3", "volume_db": -20, "duck": true},
  "captions": {"mode": "words", "max_words": 3, "pos": "center", "font": "BeVietnamPro-ExtraBold", "size": 84, "color": "#FFFFFF", "highlight": "#FFD400", "stroke": 8},
  "max_shot": 2.0,
  "scenes": [
    {"src": "mkt/footage/clip-01.mp4", "in": 1.2, "out": 4.0, "say": "Bảy giờ năm chín, chạy vào quán.", "text": "", "fit": "cover", "zoom": "in", "speed": 1.0},
    {"src": "mkt/videos/V-010-x/rec/checkin.mp4", "say": "Bấm một cái, xong.", "text": "1 chạm là vào ca"},
    {"src": "mkt/assets/screens/salary.png", "say": "Cuối tháng lương tự ra.", "zoom": "out"},
    {"card": {"bg": "#111111", "text": "Bạn bị trừ lương oan bao giờ chưa?"}, "dur": 1.6}
  ],
  "hooks": [
    {"text": "Tới sớm vẫn bị ghi trễ?", "say": "Tới sớm mà vẫn bị ghi trễ?"},
    {"text": "Chủ quán ơi, coi cái này", "say": "Chủ quán ơi, coi cái này."}
  ]
}
Chuyện 2 nhân vật (khuôn V1 tin nhắn, V10 series) — giọng theo vai, engine vẫn chung cả reel:
{
  "lang": "vi",
  "voice": {"engine": "auto", "style": "kể chuyện tự nhiên"},
  "voices": {
    "chi": {"gemini": "Kore",   "chirp": "vi-VN-Chirp3-HD-Kore",   "fpt": "banmai", "edge": "vi-VN-HoaiMyNeural", "style": "chủ quán, hơi gắt"},
    "em":  {"gemini": "Charon", "chirp": "vi-VN-Chirp3-HD-Charon", "fpt": "leminh", "edge": "vi-VN-NamMinhNeural"}
  },
  "scenes": [
    {"src": "mkt/footage/chat-01.mp4", "say": "Sao hôm qua em về sớm?", "voice": {"role": "chi"}},
    {"src": "mkt/footage/chat-02.mp4", "say": "Em chấm công rồi mà chị.", "voice": {"role": "em", "rate": 1.05}},
    {"card": {"text": "Ai đúng?"}, "dur": 1.2, "say": "Ai đúng đây?"}
  ]
}
- scene.voice = {"role": "<vai>", "voice": "<tên giọng>", "style": "<chỉ dẫn>", "rate": 1.0} (mọi khoá tuỳ chọn; chuỗi "<vai>" =
  {"role": "<vai>"}) ghi đè voice/style/rate của reel cho cảnh đó. Có role/voice → vai riêng (không thừa reel.voice.voice);
  chỉ style/rate → vẫn vai của reel ("narrator", hoặc reel.voice.role). Cảnh không có voice → vai của reel, chạy y như cũ.
- reel.voices (tuỳ chọn) = {"<vai>": {"gemini"|"chirp"|"fpt"|"elevenlabs"|"edge": "<giọng>", "voice": "<tên chung>", "style", "rate"}}.
  Ưu tiên mỗi cảnh, theo engine đang dùng: scene.voice.voice nếu hợp engine → voices[vai][engine] → tên giọng hợp engine đầu tiên
  của vai → tự chọn: vai đầu = giọng mặc định của engine, vai sau = giới tính ngược vai liền trước, chưa vai nào dùng.
- Engine chung cả reel: engine lỗi ở cảnh nào thì làm lại MỌI cảnh bằng engine kế; giọng các vai ánh xạ lại cho engine mới
  theo luật trên (thiếu map vẫn xen kẽ nam/nữ để 2 vai khác giọng). --dry-run in vai + giọng từng cảnh.
Trường thêm (tuỳ chọn): scene.keep_audio=true (giữ âm gốc của clip, khuôn V8; "say" khi đó chỉ làm phụ đề, không đọc TTS) ·
scene.fit "auto" (mặc định: lệch tỉ lệ >15% → blur, còn lại cover) · scene.zoom "in|out|pan|none" ·
card.color / card.size · music.start (giây bắt đầu trong bài) · captions.mode "words|line|none" · captions.whisper=false (tắt whisper).

Chữ "text" to giữa khung + biến thể hook có hình riêng (0.4.2; không ghi gì = y như cũ: tiêu đề nhỏ nền trắng ở mép trên):
{
  "captions": {"size": 84, "hook_style": "big"},
  "scenes": [
    {"src": "mkt/footage/clip-01.mp4", "in": 0.5, "out": 3.0, "say": "Tới sớm mà vẫn bị ghi trễ?", "text": "Tới sớm 7 phút vẫn bị ghi trễ?"},
    {"src": "mkt/assets/screens/quiz.png", "say": "Ba, hai, một.", "text": "3", "text_style": "big", "text_size": 360},
    {"card": {"text": "Câu này chọn A hay B? Bình luận nhé"}, "dur": 1.6, "text": "N3 #12", "text_pos": "top"}
  ],
  "hooks": [
    {"text": "Chủ quán ơi, coi cái này", "say": "Chủ quán ơi, coi cái này.", "src": "mkt/footage/clip-07.mp4", "in": 2.0, "out": 4.0,
     "zoom": "in", "text_pos": "bottom"},
    {"text": "Ghi trễ 3 lần, trừ nửa ngày lương", "say": "Ghi trễ ba lần là trừ nửa ngày lương.", "text_style": "title"}
  ]
}
- scene.text_style "title" (mặc định: chữ đen nền trắng, 0,78×captions.size) | "big" (chữ màu phụ đề, viền đen dày + bóng,
  1,6×captions.size, tối đa 4 dòng) · scene.text_pos "top|center|bottom" (mặc định: title → top, big → center) ·
  scene.text_size <px 16–600> ghi đè cỡ chữ. Chữ big/đổi vị trí → phụ đề tự né sang vị trí khác nếu chồng lên khối chữ.
- captions.hook_style "big" → cảnh 1 và mọi biến thể hook dùng big khi không tự ghi text_style (cover = frame 0 có chữ to).
- hooks[i] được có src | card, in, out, fit, zoom, speed, dur, text_style, text_pos, text_size (ngoài text, say): đổi src/card →
  cảnh 1 của biến thể dùng hình riêng (in/out/fit/zoom của cảnh 1 gốc bỏ, trừ khi hook ghi lại); không có → hình cảnh 1 như cũ.
  File hooks[i].src thiếu → exit 2 ngay (khi --hook-variants).
- Xuống dòng cân (card, title, big): giữ số dòng tối thiểu, các dòng dài gần bằng nhau, không để từ 1 ký tự ("A", "B", "1")
  treo cuối dòng hay đứng một mình một dòng. Phụ đề giữ cách ngắt cũ.

Hành vi chính:
- Thời lượng cảnh = max(lời đọc + 0,15s, dur nếu có, 0,8s); cảnh không lời, không dur: video = đoạn in→out, ảnh/card = 1,5s.
- Mọi cảnh dài hơn max_shot tự tách thành nhiều cú bằng nhau (≤max_shot), cú xen kẽ đổi khung cắt/độ zoom → mắt thấy cắt ≤2s.
  Ảnh tĩnh/card luôn chuyển động (zoom 100→110% hoặc pan). Video ngắn hơn cần → chậm nhẹ (≥0,8×) hoặc lặp.
- Phụ đề vẽ bằng Pillow thành PNG, overlay theo thời gian (enable=gte/lt) trong từng cú; cụm ≤max_words từ, từ đầu cụm tô highlight;
  mốc thời gian theo whisper (faster-whisper / mlx-whisper nếu cài), không thì chia theo số ký tự. "text" của cảnh = tiêu đề trên cùng
  (hoặc chữ to theo text_style/text_pos/text_size ở trên).
- Âm thanh: lời đọc đặt đúng đầu cảnh; nhạc lặp đủ dài, volume_db, duck → sidechaincompress theo giọng; loudnorm 2 lượt I=-14 TP=-1.5.
- render.json: duration, scenes[{src_type,dur,shots,src,text_style,text_pos}] (text_style/text_pos null khi cảnh không có chữ),
  hook_frame0 (frame 0 có chữ/lời), hook_frame0_big (cảnh 1 có chữ kiểu big), variants[{file,duration,hook,src,text_style,text_pos,
  frame0_big}], max_shot_len, static_ratio (thời lượng cảnh ảnh / tổng; card tính riêng ở
  card_ratio), card_ratio, tts{engine, voices [giọng thực dùng, theo thứ tự vai], roles {vai: giọng}, fallback}, music{file|null},
  captions_mode, flags ⊂ {edge_tts_fallback, no_music, static_ratio>0.3, card_ratio>0.25, shot>2.5s, no_real_footage, over_45s}.
- Kiểm cuối: đúng size (mặc định 1080×1920), H.264 yuv420p, AAC 48kHz, ≤60s; sai → exit 4.
Exit: 0 ok · 1 lỗi dựng/TTS · 2 reel.json sai / thiếu file nguồn · 4 kiểm cuối không đạt.
Env: REEL_KEEP_TMP=1 giữ thư mục tạm · REEL_JOBS=n số ffmpeg chạy song song · IZI_FONTS_DIR thêm thư mục font.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, time, unicodedata, wave
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000                                   # sample rate audio nội bộ
CPS = {"vi": 14, "en": 15, "ko": 8, "ja": 8, "hi": 13}   # ký tự/giây ước lượng (ko/ja: âm tiết, không tính khoảng trắng)
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
BASE_SCALE = 1.25                            # ảnh/card dựng nền lớn hơn khung 25% để zoom không vỡ
POS_Y = {"top": 0.24, "center": 0.56, "bottom": 0.74}   # tâm dọc của phụ đề (tỉ lệ chiều cao) — tránh vùng UI của TikTok/Reels
TITLE_Y = 0.11                               # mép trên tiêu đề "text"
TEXT_Y = {"center": 0.42, "bottom": 0.72}    # tâm dọc chữ "text" khi text_pos center/bottom (top = mép trên ở TITLE_Y)
TEXT_STYLES = ("title", "big")               # title = chữ đen nền trắng nhỏ (mặc định cũ) · big = chữ trắng viền dày ~1,6× phụ đề
TEXT_POS = ("top", "center", "bottom")
BIG_SCALE, TITLE_SCALE = 1.6, 0.78           # cỡ chữ "text" mặc định = hệ số × captions.size
HOOK_SCENE_KEYS = ("src", "in", "out", "fit", "zoom", "speed", "dur", "card", "text_pos", "text_size", "text_style")
WEIGHTS = {"thin": 100, "extralight": 200, "light": 300, "regular": 400, "medium": 500, "semibold": 600, "bold": 700,
           "extrabold": 800, "black": 900, "heavy": 900}
# Font theo ngôn ngữ (tên trong mkt/assets/fonts do fetch-assets.sh tải) rồi tới font hệ thống có dấu tiếng Việt/Hàn/Nhật.
LANG_FONTS = {"vi": ["BeVietnamPro-ExtraBold", "Inter-ExtraBold"], "en": ["Inter-ExtraBold", "BeVietnamPro-ExtraBold"],
              "ko": ["NotoSansKR-ExtraBold"], "ja": ["NotoSansJP-Bold"], "hi": []}
SYSTEM_FONTS = [("/System/Library/Fonts/AppleSDGothicNeo.ttc", 14), ("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 0),
                ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 0), ("/Library/Fonts/Arial Unicode.ttf", 0),
                ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", 0), ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
                ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0)]
SYSTEM_PREF = {"ko": [0], "ja": [1, 2], "vi": [2, 3], "en": [2, 3], "hi": [2, 3]}   # chỉ số trong SYSTEM_FONTS ưu tiên theo ngôn ngữ

LOG_T0 = time.time()
def log(msg):
    sys.stderr.write(f"[{time.time() - LOG_T0:6.1f}s] {msg}\n"); sys.stderr.flush()

class ReelError(Exception):
    def __init__(self, msg, code=1):
        super().__init__(msg); self.code = code

def sh(cmd, what="ffmpeg"):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise ReelError(f"{what} lỗi: " + (p.stderr or "")[-1500:])
    return p

def probe(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,codec_name,width,height,pix_fmt,sample_rate,r_frame_rate,channels",
                        "-of", "json", path], capture_output=True, text=True)
    if p.returncode != 0: raise ReelError(f"ffprobe không đọc được {path}: {p.stderr[-300:]}", 2)
    j = json.loads(p.stdout or "{}"); v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), None)
    try: d = float(j.get("format", {}).get("duration") or 0)
    except ValueError: d = 0.0
    return {"duration": d, "video": v, "audio": a, "w": int(v["width"]) if v else 0, "h": int(v["height"]) if v else 0}


# ---------------- font ----------------
def _font_dirs(reel_dir):
    ds = []
    if os.environ.get("IZI_FONTS_DIR"): ds.append(os.environ["IZI_FONTS_DIR"])
    ds.append(os.path.join(os.getcwd(), "mkt", "assets", "fonts"))
    d = os.path.abspath(reel_dir)
    while True:                              # đi lên từ thư mục reel.json tìm mkt/assets/fonts hoặc assets/fonts
        for sub in (("mkt", "assets", "fonts"), ("assets", "fonts")):
            ds.append(os.path.join(d, *sub))
        nd = os.path.dirname(d)
        if nd == d: break
        d = nd
    seen, out = set(), []
    for x in ds:
        if x not in seen and os.path.isdir(x): seen.add(x); out.append(x)
    return out

class FontRef:
    def __init__(self, path, index=0, weight=None, label=""):
        self.path, self.index, self.weight, self.label = path, index, weight, label or os.path.basename(path)
        self._cache = {}
        nm = (label or os.path.basename(path)).lower()
        self.bold = bool((weight and weight >= 600) or re.search(r"bold|black|heavy|w[6-9]\b|w[6-9]\.", nm) or (index and "gothicneo" in nm))
    def get(self, size):
        from PIL import ImageFont
        size = max(8, int(size))
        if size not in self._cache:
            f = ImageFont.truetype(self.path, size, index=self.index)
            if self.weight:
                try:
                    axes = f.get_variation_axes(); vals = []
                    for ax in axes:
                        nm = ax.get("name", b""); nm = nm.decode("utf-8", "ignore") if isinstance(nm, bytes) else str(nm)
                        if "weight" in nm.lower() or nm.lower() == "wght":
                            vals.append(max(ax["minimum"], min(ax["maximum"], self.weight)))
                        elif "optical" in nm.lower() or nm.lower() == "opsz":
                            vals.append(max(ax["minimum"], min(ax["maximum"], ax.get("default", ax["maximum"]))))
                        else:
                            vals.append(ax.get("default", ax["minimum"]))
                    f.set_variation_by_axes(vals)
                except Exception:
                    pass  # font tĩnh hoặc FreeType không hỗ trợ biến thể
            self._cache[size] = f
        return self._cache[size]

def _resolve_font_name(name, dirs):
    """Tên kiểu "BeVietnamPro-ExtraBold" hoặc đường dẫn file → FontRef | None."""
    if not name: return None
    if os.path.isfile(name): return FontRef(name, 0, None, name)
    for d in dirs:
        for ext in (".ttf", ".otf", ".ttc"):
            p = os.path.join(d, name + ext)
            if os.path.isfile(p): return FontRef(p, 0, None, name)
    fam, _, wname = name.partition("-")
    weight = WEIGHTS.get(wname.lower().replace(" ", ""), 700 if wname else 400)
    for d in dirs:                            # font biến thể (vd NotoSansKR[wght].ttf) + đặt trục wght
        for fn in sorted(os.listdir(d)):
            if fn.startswith(fam + "[") and fn.endswith((".ttf", ".otf")) and "Italic" not in fn:
                return FontRef(os.path.join(d, fn), 0, weight, name)
    return None

_NOTDEF = {}
def font_supports(fref, text):
    """Font có glyph cho mọi ký tự nhìn thấy trong text? So mặt nạ glyph với glyph .notdef."""
    try:
        f = fref.get(40)
    except Exception:
        return False
    key = (fref.path, fref.index)
    if key not in _NOTDEF:
        m = f.getmask("\U0010FFFD"); _NOTDEF[key] = (m.size, bytes(m))
    nd = _NOTDEF[key]
    for ch in set(text):
        if ch.isspace() or ord(ch) < 0x21: continue
        m = f.getmask(ch)
        if m.size[0] == 0 or m.size[1] == 0 or (m.size, bytes(m)) == nd:
            if unicodedata.category(ch).startswith(("Z", "C")): continue
            return False
    return True

def pick_font(want, lang, texts, reel_dir):
    dirs = _font_dirs(reel_dir); sample = EMOJI.sub("", "".join(texts)) or "Aa"
    cands = []
    for n in [want] + LANG_FONTS.get(lang, []):
        r = _resolve_font_name(n, dirs)
        if r: cands.append(r)
    order = SYSTEM_PREF.get(lang, [2, 3]) + list(range(len(SYSTEM_FONTS)))
    for i in order:
        p, idx = SYSTEM_FONTS[i]
        if os.path.isfile(p): cands.append(FontRef(p, idx, None, os.path.basename(p)))
    for c in cands:
        if font_supports(c, sample): return c
    if cands:
        log(f"cảnh báo: không font nào có đủ glyph cho chữ ({lang}) — dùng {cands[0].label}")
        return cands[0]
    raise ReelError("không tìm thấy font nào (chạy fetch-assets.sh hoặc đặt captions.font là đường dẫn .ttf)", 2)


# ---------------- vẽ chữ (Pillow) ----------------
def hex_rgba(c, alpha=255):
    c = (c or "#FFFFFF").lstrip("#")
    if len(c) == 3: c = "".join(x * 2 for x in c)
    try: return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha)
    except ValueError: return (255, 255, 255, alpha)

EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")

def tokens_of(text, lang):
    text = EMOJI.sub("", unicodedata.normalize("NFC", text or "")).strip()   # emoji không có trong font chữ → bỏ (khỏi ô vuông)
    if lang in ("ja", "zh"):
        return list(re.sub(r"\s+", " ", text)), ""   # ja: mỗi ký tự là một token, giữ khoảng trắng gốc
    return text.split(), " "

def wrap_tokens(tokens, sep, font, max_w):
    lines, cur = [], []
    for t in tokens:
        trial = sep.join(cur + [t])
        if cur and font.getlength(trial) > max_w:
            lines.append(cur); cur = [t]
        else:
            cur.append(t)
    if cur: lines.append(cur)
    return lines

def _short_word(t):
    """Từ "ngắn" không được đứng một mình / treo cuối dòng: ≤1 chữ-số (vd "A", "B", "1", "à")."""
    return len(re.sub(r"[\W_]", "", t)) <= 1

def wrap_balanced(tokens, sep, font, max_w):
    """Xuống dòng cân: giữ số dòng tối thiểu của cách ngắt tham lam, chia sao cho các dòng dài gần bằng nhau;
    phạt nặng dòng chỉ có một từ ngắn và từ ngắn (vd "A") treo cuối dòng (trừ dòng cuối). ja/zh (sep "") chỉ cân."""
    greedy = wrap_tokens(tokens, sep, font, max_w)
    n, T = len(greedy), len(tokens)
    if T <= 1 or n <= 1: return greedy
    wc = {}
    def w(i, j):
        if (i, j) not in wc: wc[(i, j)] = font.getlength(sep.join(tokens[i:j]))
        return wc[(i, j)]
    target = w(0, T) / n; INF = float("inf"); P = (max_w * 2.0) ** 2
    def cost(i, j, last):
        lw = w(i, j)
        if lw > max_w and j - i > 1: return INF
        c = (target - lw) ** 2
        if sep:
            if j - i == 1 and _short_word(tokens[i]): c += P
            if not last and _short_word(tokens[j - 1]): c += P
            if last and j - i == 1 and T > 2: c += (target * 0.6) ** 2      # dòng cuối mồ côi một từ
        return c
    best = [[INF] * (T + 1) for _ in range(n + 1)]; back = [[0] * (T + 1) for _ in range(n + 1)]
    best[0][0] = 0.0
    for k in range(1, n + 1):
        for j in range(k, T + 1):
            for i in range(k - 1, j):
                if best[k - 1][i] == INF: continue
                c = best[k - 1][i] + cost(i, j, k == n)
                if c < best[k][j]: best[k][j], back[k][j] = c, i
    if best[n][T] == INF: return greedy
    cuts, j = [], T
    for k in range(n, 0, -1):
        i = back[k][j]; cuts.append(tokens[i:j]); j = i
    return cuts[::-1]

def draw_text_block(tokens, sep, fref, size, max_w, colors, stroke=0, stroke_color=(0, 0, 0, 255), shadow=True, max_lines=3,
                    balance=False):
    """Vẽ khối chữ căn giữa → ảnh RGBA cắt sát. colors: list màu cho từng token (theo thứ tự).
    balance=True: xuống dòng cân (wrap_balanced) thay vì tham lam."""
    from PIL import Image, ImageDraw, ImageFilter
    s = size; wrap = wrap_balanced if balance else wrap_tokens
    while True:
        f = fref.get(s); lines = wrap(tokens, sep, f, max_w - 2 * stroke)
        too_wide = any(f.getlength(sep.join(l)) + 2 * stroke > max_w for l in lines)
        if (len(lines) <= max_lines and not too_wide) or s <= size * 0.55: break
        s = int(s * 0.9)
    asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.08); pad = stroke + int(s * 0.35)
    widths = [f.getlength(sep.join(l)) for l in lines]
    W = int(max(widths) + 2 * pad); H = int(lh * len(lines) + 2 * pad)
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    sh_l = Image.new("RGBA", (W, H), (0, 0, 0, 0)) if shadow else None; ds = ImageDraw.Draw(sh_l) if shadow else None
    k = 0; spw = f.getlength(sep) if sep else 0
    fake_bold = not fref.bold; fb = max(1, s // 28)
    for li, l in enumerate(lines):
        x = (W - widths[li]) / 2; y = pad + li * lh
        for t in l:
            col = colors[k] if k < len(colors) else colors[-1]; k += 1
            if shadow: ds.text((x, y + max(3, s // 14)), t, font=f, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
            if fake_bold:   # font hệ thống thường mảnh — làm đậm giả: viền đen dày hơn rồi viền cùng màu chữ
                if stroke: d.text((x, y), t, font=f, fill=stroke_color, stroke_width=stroke + fb, stroke_fill=stroke_color)
                d.text((x, y), t, font=f, fill=col, stroke_width=fb, stroke_fill=col)
            else:
                d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=stroke_color)
            x += f.getlength(t) + spw
    if shadow:
        sh_l = sh_l.filter(ImageFilter.GaussianBlur(max(2, s // 12)))
        sh_l.alpha_composite(txt); txt = sh_l
    bb = txt.getbbox()
    return txt.crop(bb) if bb else txt

def caption_png(group_tokens, sep, fref, cap, W, path):
    col = hex_rgba(cap.get("color", "#FFFFFF")); hl = hex_rgba(cap.get("highlight", "#FFD400"))
    colors = [hl] + [col] * (len(group_tokens) - 1) if cap.get("highlight") not in (None, "", False) else [col]
    img = draw_text_block(group_tokens, sep, fref, int(cap.get("size", 84)), int(W * 0.86), colors,
                          stroke=int(cap.get("stroke", 8)), max_lines=3 if cap.get("mode") == "line" else 2)
    img.save(path); return img.size

def title_png(text, lang, fref, size, W, path):
    """Tiêu đề kiểu chữ-nền-trắng của TikTok (text_style "title")."""
    from PIL import Image, ImageDraw
    toks, sep = tokens_of(text, lang)
    inner = draw_text_block(toks, sep, fref, size, int(W * 0.80), [(17, 17, 17, 255)], stroke=0, shadow=False, balance=True)
    px, py = int(size * 0.45), int(size * 0.22)
    box = Image.new("RGBA", (inner.width + 2 * px, inner.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle([0, 0, box.width - 1, box.height - 1], radius=int(size * 0.35), fill=(255, 255, 255, 240))
    box.alpha_composite(inner, (px, py)); box.save(path); return box.size

def big_png(text, lang, fref, size, cap, W, path):
    """Chữ to (text_style "big"): màu chữ phụ đề, viền đen dày + bóng, tối đa 4 dòng xuống dòng cân — hook frame 0, số đếm ngược."""
    toks, sep = tokens_of(text, lang)
    stroke = max(int(cap.get("stroke", 8) * 1.5), int(size * 0.11))
    img = draw_text_block(toks, sep, fref, size, int(W * 0.84), [hex_rgba(cap.get("color", "#FFFFFF"))], stroke=stroke,
                          shadow=True, max_lines=4, balance=True)
    img.save(path); return img.size


# ---------------- nền ảnh / card ----------------
def image_base(src, W, H, fit, path):
    from PIL import Image, ImageFilter, ImageOps
    im = Image.open(src); im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, (0, 0, 0, 255)); bg.alpha_composite(im); im = bg
    im = im.convert("RGB")
    Wb, Hb = int(W * BASE_SCALE) // 2 * 2, int(H * BASE_SCALE) // 2 * 2
    cover = ImageOps.fit(im, (Wb, Hb), Image.LANCZOS)
    if fit == "blur":
        bg = cover.filter(ImageFilter.GaussianBlur(48)).point(lambda v: int(v * 0.62))
        fg = ImageOps.contain(im, (Wb, Hb), Image.LANCZOS)
        bg.paste(fg, ((Wb - fg.width) // 2, (Hb - fg.height) // 2)); cover = bg
    cover.save(path)

def card_base(card, lang, fref, W, H, path):
    from PIL import Image
    Wb, Hb = int(W * BASE_SCALE) // 2 * 2, int(H * BASE_SCALE) // 2 * 2
    bg = Image.new("RGBA", (Wb, Hb), hex_rgba(card.get("bg", "#111111")))
    text = card.get("text", "")
    if text:
        toks, sep = tokens_of(text, lang)
        blk = draw_text_block(toks, sep, fref, int(card.get("size", 96) * BASE_SCALE), int(W * 0.82 * BASE_SCALE),
                              [hex_rgba(card.get("color", "#FFFFFF"))], stroke=0, shadow=False, max_lines=6, balance=True)
        bg.alpha_composite(blk, ((Wb - blk.width) // 2, int(Hb * 0.46 - blk.height / 2)))
    bg.convert("RGB").save(path)


# ---------------- lời & phụ đề ----------------
def est_voice(text, lang):
    t = unicodedata.normalize("NFC", text or "")
    n = len(t.replace(" ", "")) if lang in ("ko", "ja", "zh") else len(t)
    return n / float(CPS.get(lang, 14))

def caption_groups(say, lang, cap):
    """→ list cụm token (mỗi cụm ≤max_words), tách thêm ở dấu câu."""
    mode = cap.get("mode", "words")
    if mode == "none" or not (say or "").strip(): return [], " "
    toks, sep = tokens_of(say, lang)
    if mode == "line": return [toks], sep
    mw = max(1, int(cap.get("max_words", 3)))
    if sep == "": mw = mw * 3                # ja: đếm theo ký tự
    phrases, cur = [], []                    # tách cụm ở dấu câu, rồi chia đều mỗi cụm (tránh cụm mồ côi 1 từ)
    for t in toks:
        cur.append(t)
        if re.search(r"[,.;:!?…，。、！？]$", t): phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    groups = []
    for ph in phrases:
        n = int(math.ceil(len(ph) / float(mw))); k = 0
        for j in range(n):
            sz = len(ph) // n + (1 if j < len(ph) % n else 0); groups.append(ph[k:k + sz]); k += sz
    return groups, sep

_WHISPER = None
def whisper_words(wav, lang):
    """[(start, end, word)] nếu có faster-whisper/mlx-whisper, không thì None."""
    global _WHISPER
    if _WHISPER is False: return None
    try:
        if _WHISPER is None:
            try:
                from faster_whisper import WhisperModel
                _WHISPER = ("fw", WhisperModel(os.environ.get("IZI_WHISPER_MODEL", "small"), compute_type="int8"))
            except ImportError:
                import mlx_whisper  # noqa: F401
                _WHISPER = ("mlx", None)
        kind, model = _WHISPER
        if kind == "fw":
            segs, _ = model.transcribe(wav, language=lang, word_timestamps=True)
            return [(w.start, w.end, w.word) for s in segs for w in (s.words or [])]
        import mlx_whisper
        r = mlx_whisper.transcribe(wav, language=lang, word_timestamps=True,
                                   path_or_hf_repo=os.environ.get("IZI_WHISPER_MODEL", "mlx-community/whisper-small-mlx"))
        return [(w["start"], w["end"], w["word"]) for s in r.get("segments", []) for w in s.get("words", [])]
    except Exception as e:
        if _WHISPER is None or not isinstance(_WHISPER, tuple): log(f"whisper không dùng được ({type(e).__name__}) — chia theo ký tự")
        _WHISPER = False
        return None

def group_times(groups, sep, voice_dur, scene_dur, words=None):
    """Mốc (start,end) theo giây trong cảnh cho từng cụm. Cụm đầu luôn bắt đầu ở 0 (frame 0 có hook)."""
    if not groups: return []
    lens = [len(sep.join(g)) + 1 for g in groups]; tot = float(sum(lens))
    span = max(0.3, voice_dur)
    def t_at(frac):
        if words:
            wl = [len((w[2] or "").strip()) + 1 for w in words]; wt = float(sum(wl)) or 1.0; acc = 0.0
            for (s, e, _), l in zip(words, wl):
                if (acc + l) / wt >= frac: return s + (e - s) * max(0.0, min(1.0, (frac * wt - acc) / l))
                acc += l
            return words[-1][1]
        return span * frac
    out, acc = [], 0.0
    for i, l in enumerate(lens):
        a = 0.0 if i == 0 else t_at(acc / tot); acc += l
        b = scene_dur if i == len(lens) - 1 else t_at(acc / tot)
        out.append([a, b])
    for i in range(1, len(out)):              # liền mạch, tối thiểu 0,2s mỗi cụm
        out[i][0] = max(out[i][0], out[i - 1][0] + 0.2); out[i - 1][1] = out[i][0]
    out[-1][1] = scene_dur
    return [(a, b) for a, b in out]


# ---------------- WAV ----------------
def silent_wav(path, dur):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"\x00\x00" * int(round(dur * SR)))

def read_pcm(path):
    with wave.open(path, "rb") as w:
        if w.getframerate() != SR or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ReelError(f"{path}: cần WAV 48k mono 16-bit")
        return w.readframes(w.getnframes())

def wav_dur(path):
    with wave.open(path, "rb") as w: return w.getnframes() / float(w.getframerate())


# ---------------- kế hoạch cảnh ----------------
def resolve_path(p, reel_dir):
    if not p: return None
    if os.path.isabs(p): return p
    a = os.path.abspath(p)
    if os.path.exists(a): return a
    b = os.path.abspath(os.path.join(reel_dir, p))
    return b if os.path.exists(b) else a

def text_layout(s, i, cap, where):
    """Kiểu chữ "text" của cảnh → (style, pos, size). Mặc định cũ: title, top, 0,78×captions.size.
    captions.hook_style áp cho cảnh 1 (và biến thể hook) khi cảnh không ghi text_style. Sai giá trị → exit 2."""
    style = s.get("text_style") or (cap.get("hook_style") if i == 0 else None) or "title"
    if style not in TEXT_STYLES: raise ReelError(f"{where}: text_style phải là {' | '.join(TEXT_STYLES)} (đang: {style!r})", 2)
    pos = s.get("text_pos") or ("center" if style == "big" else "top")
    if pos not in TEXT_POS: raise ReelError(f"{where}: text_pos phải là {' | '.join(TEXT_POS)} (đang: {pos!r})", 2)
    size = s.get("text_size")
    if size is not None:
        try: size = int(size)
        except (TypeError, ValueError): raise ReelError(f"{where}: text_size phải là số px", 2)
        if not 16 <= size <= 600: raise ReelError(f"{where}: text_size {size} ngoài khoảng 16–600 px", 2)
    else:
        size = int(float(cap.get("size", 84)) * (BIG_SCALE if style == "big" else TITLE_SCALE))
    return style, pos, size

def load_scenes(reel, reel_dir, W, H, cap=None):
    scenes = [load_scene(i, s, reel_dir, W, H, cap or {}) for i, s in enumerate(reel.get("scenes") or [])]
    if not scenes: raise ReelError("reel.json không có cảnh nào", 2)
    return scenes

def hook_scene_raw(base_raw, hk):
    """Cảnh 1 của biến thể hook: lấy cảnh 1 gốc, ghi đè các khoá hình/chữ có trong hooks[i] (src, in, out, fit, zoom, speed,
    dur, card, text_pos, text_size, text_style, text, say). Đổi src → bỏ card và in/out cũ (thuộc clip cũ) nếu hook không ghi lại."""
    raw = dict(base_raw)
    if "src" in hk or "card" in hk:
        for k in ("src", "card", "in", "out", "fit", "zoom", "speed"): raw.pop(k, None)
    for k in HOOK_SCENE_KEYS + ("text", "say"):
        if k in hk: raw[k] = hk[k]
    return raw

def load_scene(i, s, reel_dir, W, H, cap, where=None):
    where = where or f"cảnh {i + 1}"
    sc = {"i": i, "say": unicodedata.normalize("NFC", s.get("say") or ""), "text": unicodedata.normalize("NFC", s.get("text") or ""),
          "zoom": s.get("zoom"), "speed": float(s.get("speed") or 1.0), "dur_req": s.get("dur"), "fit": s.get("fit", "auto"),
          "keep_audio": bool(s.get("keep_audio")), "raw": s}
    sc["text_style"], sc["text_pos"], sc["text_size"] = text_layout(s, i, cap, where)
    if s.get("card") is not None:
        sc["type"] = "card"; sc["card"] = dict(s["card"]) if isinstance(s["card"], dict) else {"text": str(s["card"])}
        sc["card"]["text"] = unicodedata.normalize("NFC", sc["card"].get("text", ""))
    else:
        src = resolve_path(s.get("src"), reel_dir)
        if not src: raise ReelError(f"{where}: thiếu 'src' hoặc 'card'", 2)
        if not os.path.exists(src): raise ReelError(f"{where}: không thấy file nguồn {s.get('src')}", 2)
        sc["src"] = src; ext = os.path.splitext(src)[1].lower()
        if ext in IMG_EXT:
            sc["type"] = "image"
            from PIL import Image
            with Image.open(src) as im: sw, shh = im.size
        else:
            pr = probe(src)
            if not pr["video"]: raise ReelError(f"{where}: {s.get('src')} không có hình", 2)
            sc["type"] = "video"; sc["probe"] = pr; sw, shh = pr["w"], pr["h"]
            if pr["video"].get("codec_name") in ("png", "mjpeg") and pr["duration"] < 0.1:  # ảnh lạ đuôi
                sc["type"] = "image"
        if sc["fit"] not in ("cover", "blur"):
            r_src, r_out = sw / float(max(1, shh)), W / float(H)
            sc["fit"] = "blur" if abs(r_src - r_out) / r_out > 0.15 else "cover"
        if sc["type"] == "video":
            pd = sc["probe"]["duration"] or 0.0
            a = float(s.get("in") or 0.0); b = float(s.get("out") or pd or (a + 3))
            if pd: a, b = min(a, max(0.0, pd - 0.1)), min(b, pd)
            if b <= a: raise ReelError(f"{where}: 'out' phải lớn hơn 'in'", 2)
            sc["in"], sc["out"] = a, b
    if sc["keep_audio"] and (sc["type"] != "video" or not sc["probe"]["audio"]):
        log(f"{where}: keep_audio nhưng nguồn không có âm thanh — bỏ"); sc["keep_audio"] = False
    return sc

def plan_scene(sc, fps, max_shot):
    """Tính thời lượng (khung hình) và chia cú."""
    vd = sc.get("voice_dur", 0.0) if sc["say"] and not sc["keep_audio"] else 0.0
    if sc["dur_req"] is not None: base = float(sc["dur_req"])
    elif sc["type"] == "video" and (not sc["say"] or sc["keep_audio"]): base = (sc["out"] - sc["in"]) / sc["speed"]
    else: base = 1.5 if not sc["say"] else 0.0
    dur = max(vd + 0.15 if vd else 0.0, base, 0.8)
    frames = max(1, int(round(dur * fps)))
    n = max(1, int(math.ceil(frames / (max_shot * fps) - 1e-9)))
    sizes = [frames // n + (1 if k < frames % n else 0) for k in range(n)]
    offs = [sum(sizes[:k]) for k in range(n)]
    sc.update({"frames": frames, "dur": frames / float(fps), "shots": [{"k": k, "frames": sizes[k], "off": offs[k]} for k in range(n)]})
    return sc


# ---------------- dựng cú ----------------
def zoom_profile(sc):
    """(z_đầu, z_cuối, pan?) của cả cảnh; cú lẻ thêm 'punch' ×1.12 và đổi tâm khung."""
    z = sc["zoom"]
    if sc["type"] == "card": return (1.0, 1.05, False) if z != "out" else (1.05, 1.0, False)
    if sc["type"] == "image":
        if z is None or z == "": z = "in" if sc["i"] % 2 == 0 else "out"
    if z == "in": return (1.0, 1.10 if sc["type"] == "image" else 1.08, False)
    if z == "out": return (1.10 if sc["type"] == "image" else 1.08, 1.0, False)
    if z == "pan": return (1.12, 1.12, True)
    return (1.0, 1.0, False)

FOCUS = [(0.0, 0.0), (-0.5, -0.35), (0.5, 0.35), (0.0, -0.5)]

def motion_filter(sc, shot, W, H, fps):
    z0, z1, pan = zoom_profile(sc); D = sc["dur"]; t0 = shot["off"] / float(fps)
    punch = 1.0 if shot["k"] % 2 == 0 else (1.06 if sc["type"] == "card" else 1.12)
    fx, fy = (0.0, 0.0) if sc["type"] == "card" else FOCUS[shot["k"] % len(FOCUS)]
    if sc["type"] == "card": fx, fy = 0.0, 0.0
    prog = f"clip(({t0:.4f}+t)/{D:.4f},0,1)"   # kẹp 0..1: bộ lọc có thể nhận khung vượt thời lượng cú
    zexpr = f"max(1,{punch:.4f}*({z0:.4f}+({z1 - z0:.4f})*{prog}))"
    xexpr = f"(iw-{W})/2*(1+({fx:.3f}))"
    if pan: xexpr = f"(iw-{W})/2*(1+(-0.8+1.6*{prog}))"
    yexpr = f"(ih-{H})/2*(1+({fy:.3f}))"
    return (f"scale=w='2*ceil({W}*{zexpr}/2)':h='2*ceil({H}*{zexpr}/2)':eval=frame:flags=bicubic,"
            f"crop={W}:{H}:x='{xexpr}':y='{yexpr}',setsar=1")

def fit_filter(fit, W, H):
    if fit == "blur":
        return (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,"
                f"eq=brightness=-0.12[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"

X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high"]

def make_segment(sc, W, H, fps, work):
    """Video nguồn → đoạn đã cắt in/out, áp speed, vừa khung W×H, fps chuẩn (không âm thanh)."""
    avail = sc["out"] - sc["in"]; need_src = sc["dur"] * sc["speed"]
    if avail >= need_src - 1e-3: spd, loop, take = sc["speed"], False, need_src
    elif avail / sc["dur"] >= 0.8 * sc["speed"]: spd, loop, take = avail / sc["dur"], False, avail   # chậm nhẹ
    else: spd, loop, take = sc["speed"], True, avail
    seg = os.path.join(work, f"seg{sc['i']}.mp4")
    vf = f"setpts=PTS/{spd:.5f},fps={fps},{fit_filter(sc['fit'], W, H)},format=yuv420p"
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{sc['in']:.3f}", "-t", f"{take:.3f}", "-i", sc["src"],
        "-filter_complex", "[0:v]" + vf + "[v]", "-map", "[v]", "-an"] + X264[:4] + ["-crf", "16", "-pix_fmt", "yuv420p", seg])
    sc["seg"], sc["seg_len"], sc["seg_loop"], sc["speed_eff"] = seg, max(0.04, take / spd), loop, spd
    if loop: log(f"cảnh {sc['i'] + 1}: video nguồn ngắn ({avail:.2f}s) — lặp lại cho đủ {sc['dur']:.2f}s")

def prepare_scene_assets(sc, reel, lang, cap, fonts, W, H, fps, work, tag=""):
    """Nền (ảnh/card/segment) + PNG tiêu đề + PNG phụ đề có mốc thời gian."""
    pre = os.path.join(work, f"s{sc['i']}{tag}")
    if sc["type"] == "image":
        sc["base"] = pre + "-base.png"; image_base(sc["src"], W, H, sc["fit"], sc["base"])
    elif sc["type"] == "card":
        sc["base"] = pre + "-base.png"; card_base(sc["card"], lang, fonts["card"], W, H, sc["base"])
    overlays = []; text_box = None
    style, tpos, tsize = sc.get("text_style", "title"), sc.get("text_pos", "top"), sc.get("text_size") or int(cap.get("size", 84) * TITLE_SCALE)
    if sc["text"]:
        p = pre + "-title.png"
        if style == "big": w, h = big_png(sc["text"], lang, fonts["title"], tsize, cap, W, p)
        else: w, h = title_png(sc["text"], lang, fonts["title"], tsize, W, p)
        if tpos == "top": y = int(H * TITLE_Y)
        else: y = int(H * TEXT_Y[tpos] - h / 2)
        y = max(int(H * 0.06), min(y, int(H * 0.84) - h))   # tránh mép trên (thanh trạng thái) và vùng UI dưới của TikTok/Reels
        overlays.append({"png": p, "x": (W - w) // 2, "y": y, "a": 0.0, "b": sc["dur"] + 1})
        text_box = (y, y + h)
    groups, sep = caption_groups(sc["say"], lang, cap)
    words = None
    if groups and sc.get("voice_wav") and cap.get("whisper", True) is not False and not sc.get("silent"):
        words = whisper_words(sc["voice_wav"], lang)
    vd = sc["dur"] if sc["keep_audio"] else (sc.get("voice_dur") or est_voice(sc["say"], lang))
    times = group_times(groups, sep, min(vd, sc["dur"]), sc["dur"], words)
    pos = cap.get("pos", "center")
    if sc["type"] == "card" and pos == "center": pos = "bottom"   # không đè chữ của card
    custom_text = style != "title" or tpos != "top"
    if text_box and custom_text:                                    # chữ big / đổi vị trí → phụ đề né khối chữ
        ch = int(cap.get("size", 84)) * 2.6
        def hits(ps):
            cy = H * POS_Y.get(ps, 0.56); return cy + ch / 2 > text_box[0] and cy - ch / 2 < text_box[1]
        if hits(pos):
            pos = next((ps for ps in ("bottom", "center", "top") if ps != pos and not hits(ps)), pos)
    sc["captions"] = []
    for gi, (g, (a, b)) in enumerate(zip(groups, times)):
        p = f"{pre}-cap{gi}.png"; w, h = caption_png(g, sep, fonts["caption"], cap, W, p)
        overlays.append({"png": p, "x": (W - w) // 2, "y": int(H * POS_Y.get(pos, 0.56) - h / 2), "a": a, "b": b})
        sc["captions"].append({"text": sep.join(g), "a": a, "b": b})
    sc["overlays"] = overlays

def render_shot(sc, shot, W, H, fps, work, tag=""):
    out = os.path.join(work, f"shot{sc['i']}{tag}-{shot['k']}.mp4")
    t0 = shot["off"] / float(fps); t1 = (shot["off"] + shot["frames"]) / float(fps)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if sc["type"] == "video":
        ss = t0 % sc["seg_len"] if sc["seg_loop"] else min(t0, max(0.0, sc["seg_len"] - 0.05))
        if sc["seg_loop"]: cmd += ["-stream_loop", "-1"]
        cmd += ["-ss", f"{ss:.4f}", "-i", sc["seg"]]
    else:
        cmd += ["-loop", "1", "-framerate", str(fps), "-i", sc["base"]]
    ovs = [o for o in sc["overlays"] if o["a"] < t1 - 1e-6 and o["b"] > t0 + 1e-6]
    for o in ovs: cmd += ["-i", o["png"]]
    fc = [f"[0:v]fps={fps},{motion_filter(sc, shot, W, H, fps)}[m0]"]
    last = "m0"
    for j, o in enumerate(ovs):
        a, b = max(0.0, o["a"] - t0), o["b"] - t0
        fc.append(f"[{last}][{j + 1}:v]overlay=x={o['x']}:y={o['y']}:eof_action=repeat:enable='gte(t,{a:.4f})*lt(t,{b:.4f})'[m{j + 1}]")
        last = f"m{j + 1}"
    fc.append(f"[{last}]format=yuv420p[out]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[out]", "-frames:v", str(shot["frames"]), "-r", str(fps), "-an"] + X264 + \
           ["-video_track_timescale", str(fps * 512), out]
    sh(cmd, f"dựng cảnh {sc['i'] + 1} cú {shot['k'] + 1}")
    return out


# ---------------- âm thanh ----------------
def build_voice_track(scenes, fps, work, name):
    starts, t = [], 0
    for sc in scenes: starts.append(t); t += sc["frames"]
    total = int(round(t / float(fps) * SR)); buf = bytearray(total * 2)
    for sc, st in zip(scenes, starts):
        w = sc.get("voice_wav")
        if not w: continue
        pcm = read_pcm(w); off = int(round(st / float(fps) * SR)) * 2
        pcm = pcm[: max(0, min(len(pcm), int(sc["frames"] / float(fps) * SR) * 2, len(buf) - off))]
        buf[off:off + len(pcm)] = pcm
    p = os.path.join(work, name)
    with wave.open(p, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(bytes(buf))
    return p, t / float(fps)

def mix_audio(voice, T, music, work, name):
    """Giọng + nhạc (duck) → loudnorm 2 lượt → WAV 48k stereo."""
    pre = os.path.join(work, name + "-pre.wav")
    fmt = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
    if music:
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", voice, "-stream_loop", "-1"]
        if float(music.get("start") or 0) > 0: cmd += ["-ss", str(float(music["start"]))]
        cmd += ["-i", music["path"]]
        vol = float(music.get("volume_db", -20)); fade = max(0.0, T - 1.2)
        fc = (f"[0:a]{fmt},asplit=2[v][vsc];[1:a]{fmt},atrim=0:{T:.3f},asetpts=PTS-STARTPTS,volume={vol}dB,"
              f"afade=t=out:st={fade:.3f}:d=1.2[m];")
        if music.get("duck", True):
            fc += "[m][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400:makeup=1[md];[v][md]amix=inputs=2:duration=first:normalize=0[a]"
        else:
            fc += "[vsc]anullsink;[v][m]amix=inputs=2:duration=first:normalize=0[a]"
        sh(cmd + ["-filter_complex", fc, "-map", "[a]", "-t", f"{T:.3f}", "-c:a", "pcm_s16le", pre], "trộn nhạc")
    else:
        sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", voice, "-af", fmt, "-t", f"{T:.3f}", "-c:a", "pcm_s16le", pre])
    out = os.path.join(work, name + ".wav")
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr or "", re.S)
    meas = json.loads(m.group(0)) if m else None
    if not meas or meas.get("input_i") in ("-inf", "inf") or float(meas.get("input_i", "-99")) < -70:
        shutil.copy(pre, out); return out, None          # im lặng (test --no-tts không nhạc) — bỏ loudnorm
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
          f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true,"
          f"aresample=48000")
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", pre, "-af", ln, "-t", f"{T:.3f}", "-c:a", "pcm_s16le", out], "loudnorm")
    return out, float(meas["input_i"])


# ---------------- ghép + xuất ----------------
def concat_mux(shot_files, audio, T, out, work, name):
    lst = os.path.join(work, name + "-list.txt")
    with open(lst, "w") as f:
        for s in shot_files: f.write("file '" + s.replace("'", "'\\''") + "'\n")
    vid = os.path.join(work, name + "-v.mp4")
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], "ghép cú")
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", vid, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{T:.3f}", "-movflags", "+faststart", out], "xuất mp4")

def fmt_srt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_srt_txt(scenes, fps, base):
    srt, txt, t = [], [], 0.0
    for sc in scenes:
        for c in sc.get("captions", []):
            srt.append(f"{len(srt) + 1}\n{fmt_srt(t + c['a'])} --> {fmt_srt(t + c['b'])}\n{c['text']}\n")
        if sc["say"]: txt.append(f"[{int(t // 60):02d}:{t % 60:04.1f}] {sc['say']}")
        t += sc["frames"] / float(fps)
    open(base + ".srt", "w", encoding="utf-8").write("\n".join(srt))
    open(base + ".txt", "w", encoding="utf-8").write("\n".join(txt) + ("\n" if txt else ""))

def contact_sheet(video, path, work):
    from PIL import Image, ImageDraw, ImageFont
    fd = os.path.join(work, "contact"); os.makedirs(fd, exist_ok=True)
    sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", video, "-vf", "fps=1,scale=270:480", os.path.join(fd, "%04d.png")])
    frames = sorted(os.listdir(fd))
    if not frames: raise ReelError("không trích được khung hình cho contact.png")
    cols = 6; rows = int(math.ceil(len(frames) / float(cols)))
    sheet = Image.new("RGB", (cols * 270, rows * 480), (20, 20, 20)); d = ImageDraw.Draw(sheet)
    try: lf = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 22)
    except Exception: lf = ImageFont.load_default()
    for k, fn in enumerate(frames):
        im = Image.open(os.path.join(fd, fn)).convert("RGB"); x, y = (k % cols) * 270, (k // cols) * 480
        sheet.paste(im, (x, y)); d.rectangle([x, y, x + 46, y + 28], fill=(0, 0, 0)); d.text((x + 5, y + 2), f"{k}s", fill=(255, 255, 0), font=lf)
    sheet.save(path)

def final_check(path, W, H):
    pr = probe(path); v, a = pr["video"], pr["audio"]; errs = []
    if not v or v.get("codec_name") != "h264": errs.append("video không phải H.264")
    if v and v.get("pix_fmt") != "yuv420p": errs.append(f"pix_fmt {v.get('pix_fmt')} ≠ yuv420p")
    if v and (pr["w"], pr["h"]) != (W, H): errs.append(f"kích thước {pr['w']}×{pr['h']} ≠ {W}×{H}")
    if not a or a.get("codec_name") != "aac": errs.append("không có audio AAC")
    elif str(a.get("sample_rate")) != "48000": errs.append(f"audio {a.get('sample_rate')}Hz ≠ 48000")
    if pr["duration"] > 60.0: errs.append(f"dài {pr['duration']:.1f}s > 60s")
    return pr, errs


# ---------------- TTS ----------------
def _tts():
    sys.dont_write_bytecode = True
    if HERE not in sys.path: sys.path.insert(0, HERE)
    import tts as TTS
    return TTS

def check_voice_cfg(reel):
    """Kiểm reel.voice / reel.voices / scene.voice (sai → exit 2)."""
    rv = reel.get("voice")
    if rv is not None and not isinstance(rv, dict): raise ReelError("'voice' phải là object", 2)
    vs = reel.get("voices")
    if vs is not None and not (isinstance(vs, dict) and all(isinstance(x, dict) for x in vs.values())):
        raise ReelError('\'voices\' phải dạng {"<vai>": {"gemini": "...", "edge": "...", "style": "...", "rate": 1.0}}', 2)
    for i, s in enumerate(reel.get("scenes") or []):
        v = s.get("voice")
        if v is None or isinstance(v, str): continue
        if not isinstance(v, dict):
            raise ReelError(f'cảnh {i + 1}: \'voice\' phải dạng {{"role": "...", "voice": "...", "style": "...", "rate": 1.0}}', 2)
        try: float(v.get("rate") or 1.0)
        except (TypeError, ValueError): raise ReelError(f"cảnh {i + 1}: voice.rate phải là số", 2)

def scene_voice_req(reel, raw):
    """Yêu cầu giọng của một cảnh (chưa theo engine) → {role, name, style, rate}.
    scene.voice có "role"/"voice" → vai riêng, KHÔNG thừa tên giọng của reel; chỉ có style/rate → vẫn là vai của reel."""
    rv = reel.get("voice") or {}; sv = raw.get("voice") if isinstance(raw, dict) else None
    if isinstance(sv, str): sv = {"role": sv}
    sv = sv or {}
    if sv.get("role") or sv.get("voice"):
        role, name = str(sv.get("role") or sv.get("voice")), str(sv.get("voice") or "")
    else:
        role, name = str(rv.get("role") or "narrator"), str(rv.get("voice") or "")
    ent = (reel.get("voices") or {}).get(role) or {}
    style = sv["style"] if "style" in sv else ent["style"] if "style" in ent else rv.get("style", "")
    rate = float(sv.get("rate") or ent.get("rate") or rv.get("rate") or 1.0)
    return {"role": role, "name": name, "style": style or "", "rate": rate}

def voice_plan(scenes, reel, lang, engine, TTS):
    """Ánh xạ giọng theo vai cho MỘT engine → ({i: {role, voice, style, rate}}, {vai: giọng}).
    Mỗi cảnh: scene.voice.voice hợp engine → giọng của vai. Giọng của vai: reel.voices[vai][engine] (hoặc ["voice"] nếu hợp)
    → tên giọng đầu tiên hợp engine trong các cảnh của vai → tự chọn: vai đầu = giọng mặc định của engine, vai sau = giới tính
    ngược vai liền trước, chưa vai nào dùng (2 vai luôn khác giọng)."""
    reqs = {sc["i"]: scene_voice_req(reel, sc["raw"]) for sc in scenes}
    order = []
    for sc in scenes:
        if reqs[sc["i"]]["role"] not in order: order.append(reqs[sc["i"]]["role"])
    vmap = reel.get("voices") or {}
    def explicit(role):
        ent = vmap.get(role) or {}
        v = ent.get(engine) or TTS.voice_match(engine, lang, str(ent.get("voice") or ""))
        if v: return str(v)
        for sc in scenes:
            r = reqs[sc["i"]]
            m = TTS.voice_match(engine, lang, r["name"]) if r["role"] == role else None
            if m: return m
        return None
    role_v = {ro: explicit(ro) for ro in order}
    used = {v for v in role_v.values() if v}
    pool = TTS.voice_pool(engine, lang); default = TTS.voice_for(engine, lang, "")
    prev = None
    for k, ro in enumerate(order):
        if not role_v[ro]:
            if k == 0: want = TTS.gender_of(engine, default)
            else: want = {"f": "m", "m": "f"}.get(TTS.gender_of(engine, prev))
            if k == 0 and default not in used: pick = default
            else:
                pick = next((v for v in pool if v not in used and (want is None or TTS.gender_of(engine, v) == want)), None) or \
                       next((v for v in pool if v not in used), None) or default
            role_v[ro] = pick; used.add(pick)
        prev = role_v[ro]
    out = {}
    for sc in scenes:
        r = reqs[sc["i"]]
        out[sc["i"]] = {"role": r["role"], "voice": TTS.voice_match(engine, lang, r["name"]) or role_v[r["role"]],
                        "style": r["style"], "rate": r["rate"]}
    return out, role_v

def run_tts(scenes, reel, lang, work, no_tts, tag=""):
    """Engine chung cả reel: thử engine theo thứ tự, engine nào đọc được MỌI cảnh thì dùng (không trộn engine).
    Giọng theo cảnh/vai (scene.voice, reel.voices) được ánh xạ lại cho engine đang thử (voice_plan)."""
    need = [sc for sc in scenes if sc["say"] and not sc["keep_audio"]]
    vc = reel.get("voice") or {}
    if no_tts or not need:
        for sc in need:
            sc["voice_dur"] = est_voice(sc["say"], lang); sc["voice_wav"] = os.path.join(work, f"v{sc['i']}{tag}.wav"); sc["silent"] = True
            silent_wav(sc["voice_wav"], sc["voice_dur"])
        return {"engine": "none" if no_tts else None, "voices": [], "roles": {}, "fallback": False, "tried": []}
    TTS = _tts()
    # Vai xếp theo mọi cảnh có lời của reel (không chỉ cảnh đang đọc) → biến thể hook giữ đúng giọng từng vai.
    mine = {sc["i"]: sc for sc in need}
    allsc = sorted([mine.pop(sc["i"], sc) for sc in reel.get("_speak_scenes", [])] + list(mine.values()), key=lambda s: s["i"])
    req = vc.get("engine") or "auto"; locked = reel.get("_tts_locked")
    engines = [locked] if locked else TTS.plan(lang, req)
    tried, errors = [], {}
    for e in engines:
        tried.append(e); used = []
        vp, role_v = voice_plan(allsc, reel, lang, e, TTS)
        try:
            for sc in need:
                p = os.path.join(work, f"v{sc['i']}{tag}.wav"); a = vp[sc["i"]]
                r = TTS.synth_one(e, sc["say"], lang, p, a["voice"], a["style"], a["rate"])
                sc["voice_wav"], sc["voice_dur"], sc["silent"] = p, r["duration"], False
                if r["voice"] not in used: used.append(r["voice"])
                log(f"giọng cảnh {sc['i'] + 1} [{a['role']}]: {e}/{r['voice']} {r['duration']:.2f}s{' (cache)' if r.get('cached') else ''}")
            reel["_tts_locked"] = e
            roles = {ro: v for ro, v in role_v.items() if any(vp[sc["i"]]["role"] == ro for sc in need)}
            return {"engine": e, "voices": used, "roles": roles, "fallback": e == "edge", "tried": tried, "errors": errors}
        except TTS.TTSError as ex:
            errors[e] = str(ex); log(f"tts {e} lỗi: {ex} — thử engine kế")
    raise ReelError("không tạo được giọng đọc (" + "; ".join(f"{k}: {v}" for k, v in errors.items()) +
                    (")" if tried else "không có engine khả dụng)") + " — kiểm khoá bằng check-tools.sh, hoặc --no-tts để thử", 1)

def keep_audio_tracks(scenes, fps, work):
    for sc in scenes:
        if not sc["keep_audio"]: continue
        p = os.path.join(work, f"ka{sc['i']}.wav"); spd = sc.get("speed_eff", sc["speed"]); at = []
        r = spd
        while r > 2.0: at.append("atempo=2.0"); r /= 2.0
        while r < 0.5: at.append("atempo=0.5"); r /= 0.5
        at.append(f"atempo={r:.5f}")
        sh(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{sc['in']:.3f}", "-t", f"{min(sc['out'] - sc['in'], sc['dur'] * spd):.3f}",
            "-i", sc["src"], "-vn", "-af", ",".join(at), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", p], "âm gốc")
        sc["voice_wav"] = p


# ---------------- chính ----------------
def stats(scenes, fps, tts_info, music, cap, max_shot):
    T = sum(sc["frames"] for sc in scenes) / float(fps)
    by = {"video": 0.0, "image": 0.0, "card": 0.0}
    for sc in scenes: by[sc["type"]] += sc["dur"]
    msl = max(sh_["frames"] for sc in scenes for sh_ in sc["shots"]) / float(fps)
    flags = []
    if tts_info.get("engine") == "edge": flags.append("edge_tts_fallback")
    if not music: flags.append("no_music")
    if T and by["image"] / T > 0.3: flags.append("static_ratio>0.3")
    if T and by["card"] / T > 0.25: flags.append("card_ratio>0.25")
    if msl > 2.5: flags.append("shot>2.5s")
    if not any(sc["type"] == "video" for sc in scenes): flags.append("no_real_footage")
    if T > 45.0: flags.append("over_45s")
    return {"duration": round(T, 3),
            "scenes": [{"src_type": sc["type"], "dur": round(sc["dur"], 3), "shots": len(sc["shots"]),
                        "src": os.path.relpath(sc["src"]) if sc.get("src") else None,
                        "text_style": sc.get("text_style") if sc["text"] else None,
                        "text_pos": sc.get("text_pos") if sc["text"] else None} for sc in scenes],
            "hook_frame0_big": bool(scenes[0]["text"] and scenes[0].get("text_style") == "big"),
            "max_shot_len": round(msl, 3), "static_ratio": round(by["image"] / T, 3) if T else 0.0,
            "card_ratio": round(by["card"] / T, 3) if T else 0.0,
            "tts": {"engine": tts_info.get("engine"), "voices": tts_info.get("voices", []), "roles": tts_info.get("roles", {}),
                    "fallback": bool(tts_info.get("fallback"))},
            "music": {"file": music.get("file_rel") if music else None}, "captions_mode": cap.get("mode", "words"), "flags": flags}

def main():
    ap = argparse.ArgumentParser(description="Dựng video dọc từ reel.json (xem docstring đầu file).")
    ap.add_argument("reel"); ap.add_argument("out")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--no-tts", action="store_true")
    ap.add_argument("--hook-variants", action="store_true")
    a = ap.parse_args()
    try:
        return run(a)
    except ReelError as e:
        log("LỖI: " + str(e)); print(json.dumps({"error": str(e)}, ensure_ascii=False)); return e.code

def run(a):
    try:
        reel = json.load(open(a.reel, encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ReelError(f"không đọc được {a.reel}: {e}", 2)
    reel_dir = os.path.dirname(os.path.abspath(a.reel))
    size = reel.get("size") or [1080, 1920]
    if isinstance(size, str): size = [int(x) for x in size.lower().split("x")]
    W, H = int(size[0]) // 2 * 2, int(size[1]) // 2 * 2; fps = int(reel.get("fps") or 30)
    lang = (reel.get("lang") or "vi").split("-")[0].lower(); max_shot = float(reel.get("max_shot") or 2.0)
    cap = dict({"mode": "words", "max_words": 3, "pos": "center", "font": "", "size": 84, "color": "#FFFFFF", "highlight": "#FFD400",
                "stroke": 8}, **(reel.get("captions") or {}))
    music = None; mcfg = reel.get("music") or {}
    if isinstance(mcfg, str): mcfg = {"file": mcfg}
    if mcfg.get("file"):
        mp = resolve_path(mcfg["file"], reel_dir)
        if os.path.exists(mp): music = dict(mcfg, path=mp, file_rel=mcfg["file"])
        else: log(f"cảnh báo: không thấy nhạc {mcfg['file']} — dựng không nhạc (cờ no_music)")
    check_voice_cfg(reel)
    if cap.get("hook_style") not in (None, "", *TEXT_STYLES):
        raise ReelError(f"captions.hook_style phải là {' | '.join(TEXT_STYLES)} (đang: {cap.get('hook_style')!r})", 2)
    scenes = load_scenes(reel, reel_dir, W, H, cap)
    hooks = reel.get("hooks") or []
    if not isinstance(hooks, list) or not all(isinstance(h, dict) for h in hooks):
        raise ReelError('\'hooks\' phải dạng [{"text": "...", "say": "...", "src": "...", "text_style": "big"}, …]', 2)
    hook_scenes = []                                   # kiểm sớm hình/kiểu chữ riêng của từng biến thể hook (sai → exit 2)
    if a.hook_variants:
        for hi, hk in enumerate(hooks):
            hook_scenes.append(load_scene(0, hook_scene_raw(scenes[0]["raw"], hk), reel_dir, W, H, cap, where=f"hooks[{hi}]"))
    reel["_speak_scenes"] = [sc for sc in scenes if sc["say"] and not sc["keep_audio"]]

    if a.dry_run:
        for sc in scenes:
            if sc["say"] and not sc["keep_audio"]: sc["voice_dur"] = est_voice(sc["say"], lang)
            plan_scene(sc, fps, max_shot)
        vc = reel.get("voice") or {}
        eng = "none" if a.no_tts else (vc.get("engine") or "auto")
        TTS = _tts()
        if eng == "auto":
            pl = TTS.plan(lang, "auto"); eng = pl[0] if pl else "none"
        sp = reel["_speak_scenes"]
        if eng in TTS.ENGINES and sp:
            vp, role_v = voice_plan(sp, reel, lang, eng, TTS)
        else:   # không đọc TTS → chỉ in vai + giọng yêu cầu
            vp = {}
            for sc in sp:
                x = scene_voice_req(reel, sc["raw"]); vp[sc["i"]] = dict(x, voice=x["name"] or "(mặc định)")
            role_v = {}
            for x in vp.values(): role_v.setdefault(x["role"], x["voice"])
        st = stats(scenes, fps, {"engine": eng, "fallback": eng == "edge"}, music, cap, max_shot)
        print(f"KẾ HOẠCH {a.out} — {lang} {W}×{H}@{fps} · max_shot {max_shot}s · giọng dự kiến: {eng}"
              + (" · vai: " + ", ".join(f"{ro}={v}" for ro, v in role_v.items()) if role_v else ""))
        t = 0.0
        for sc in scenes:
            src = os.path.basename(sc["src"]) if sc.get("src") else "card: " + sc["card"].get("text", "")[:30]
            shots = ", ".join(f"{s['frames'] / fps:.2f}" for s in sc["shots"])
            print(f"#{sc['i'] + 1:<2} {t:5.2f}s  {sc['type']:<5} {sc['dur']:5.2f}s  {len(sc['shots'])} cú [{shots}]  {src}")
            if sc["say"]: print(f"      lời ({est_voice(sc['say'], lang):.1f}s ước): {sc['say']}")
            if sc["i"] in vp:
                x = vp[sc["i"]]
                print(f"      giọng [{x['role']}]: {eng}/{x['voice']}" + (f" · style «{x['style']}»" if x["style"] else "")
                      + (f" · rate {x['rate']:g}" if abs(x["rate"] - 1.0) > 1e-6 else ""))
            if sc["text"]: print(f"      chữ [{sc['text_style']} · {sc['text_pos']} · {sc['text_size']}px]: {sc['text']}")
            t += sc["dur"]
        if a.hook_variants:
            for i, (h, hs) in enumerate(zip(hooks, hook_scenes)):
                img = os.path.basename(hs["src"]) if hs.get("src") else "card: " + hs["card"].get("text", "")[:30]
                print(f"biến thể out-h{i + 2}: chữ «{hs['text']}» [{hs['text_style']} · {hs['text_pos']} · {hs['text_size']}px] · "
                      f"lời «{hs['say']}» ({est_voice(hs['say'], lang):.1f}s ước) · hình {img}"
                      + (" (riêng)" if any(k in h for k in ("src", "card")) else " (như cảnh 1)"))
        print(json.dumps({"dry_run": True, "duration_est": st["duration"], "max_shot_len": st["max_shot_len"],
                          "static_ratio": st["static_ratio"], "card_ratio": st["card_ratio"], "flags": st["flags"],
                          "engine": eng, "roles": role_v,
                          "scene_voices": [{"scene": i + 1, "role": x["role"], "voice": x["voice"]} for i, x in sorted(vp.items())],
                          "scenes": st["scenes"], "hook_frame0_big": st["hook_frame0_big"],
                          "hook_variants": [{"file": f"out-h{i + 2}.mp4", "src": os.path.relpath(hs["src"]) if hs.get("src") else None,
                                             "text_style": hs["text_style"] if hs["text"] else None, "text_pos": hs["text_pos"]}
                                            for i, hs in enumerate(hook_scenes)]}, ensure_ascii=False))
        return 0

    out = os.path.abspath(a.out); odir = os.path.dirname(out); os.makedirs(odir, exist_ok=True)
    base = os.path.splitext(out)[0]
    work = tempfile.mkdtemp(prefix="reel-")
    try:
        log(f"giọng đọc ({'im lặng --no-tts' if a.no_tts else (reel.get('voice') or {}).get('engine', 'auto')})…")
        tts_info = run_tts(scenes, reel, lang, work, a.no_tts)
        for sc in scenes: plan_scene(sc, fps, max_shot)
        texts = [sc["say"] for sc in scenes] + [h.get("say", "") for h in hooks]
        fc_cap = pick_font(cap.get("font"), lang, texts, reel_dir)
        fc_title = pick_font(cap.get("title_font") or cap.get("font"), lang, [sc["text"] for sc in scenes] +
                             [h.get("text", "") for h in hooks], reel_dir)
        fc_card = pick_font(cap.get("title_font") or cap.get("font"), lang,
                            [sc["card"].get("text", "") for sc in scenes if sc["type"] == "card"], reel_dir)
        fonts = {"caption": fc_cap, "title": fc_title, "card": fc_card}
        log(f"font phụ đề: {fc_cap.label}")
        jobs = int(os.environ.get("REEL_JOBS") or max(2, min(6, (os.cpu_count() or 4) // 2)))
        with ThreadPoolExecutor(jobs) as ex:
            list(ex.map(lambda sc: make_segment(sc, W, H, fps, work), [sc for sc in scenes if sc["type"] == "video"]))
        keep_audio_tracks(scenes, fps, work)
        for sc in scenes: prepare_scene_assets(sc, reel, lang, cap, fonts, W, H, fps, work)
        n_shots = sum(len(sc["shots"]) for sc in scenes)
        log(f"dựng {n_shots} cú / {len(scenes)} cảnh (song song {jobs})…")
        with ThreadPoolExecutor(jobs) as ex:
            futs = {(sc["i"], s["k"]): ex.submit(render_shot, sc, s, W, H, fps, work) for sc in scenes for s in sc["shots"]}
            shot_files = {k: f.result() for k, f in futs.items()}
        for sc in scenes: sc["shot_files"] = [shot_files[(sc["i"], s["k"])] for s in sc["shots"]]
        voice, T = build_voice_track(scenes, fps, work, "voice.wav")
        log("trộn âm thanh (duck + loudnorm)…")
        audio, lufs_in = mix_audio(voice, T, music, work, "mix")
        concat_mux([f for sc in scenes for f in sc["shot_files"]], audio, T, out, work, "main")
        write_srt_txt(scenes, fps, base)
        contact = os.path.join(odir, "contact.png"); contact_sheet(out, contact, work)
        pr, errs = final_check(out, W, H)

        variants = []
        if a.hook_variants:
            if not hooks: log("--hook-variants nhưng reel.json không có 'hooks'")
            for hi, hk in enumerate(hooks):
                vname = f"{base}-h{hi + 2}.mp4"
                try:
                    s0 = hook_scenes[hi]          # cảnh 1 riêng của biến thể: hình (src/card/in/out/fit/zoom) + chữ + lời của hooks[i]
                    vs = [s0] + scenes[1:]
                    run_tts([s0], reel, lang, work, a.no_tts, tag=f"h{hi + 2}")
                    plan_scene(s0, fps, max_shot)
                    if s0["type"] == "video": make_segment(s0, W, H, fps, work)
                    if s0["keep_audio"]: keep_audio_tracks([s0], fps, work)
                    prepare_scene_assets(s0, reel, lang, cap, fonts, W, H, fps, work, tag=f"h{hi + 2}")
                    with ThreadPoolExecutor(jobs) as ex:
                        s0["shot_files"] = list(ex.map(lambda s: render_shot(s0, s, W, H, fps, work, tag=f"h{hi + 2}"), s0["shots"]))
                    vv, vT = build_voice_track(vs, fps, work, f"voice-h{hi + 2}.wav")
                    va, _ = mix_audio(vv, vT, music, work, f"mix-h{hi + 2}")
                    concat_mux([f for sc in vs for f in sc["shot_files"]], va, vT, vname, work, f"h{hi + 2}")
                    write_srt_txt(vs, fps, os.path.splitext(vname)[0])
                    _, verrs = final_check(vname, W, H); errs += [f"{os.path.basename(vname)}: {e}" for e in verrs]
                    variants.append({"file": os.path.basename(vname), "duration": round(vT, 3), "hook": hk,
                                     "src": os.path.relpath(s0["src"]) if s0.get("src") else None,
                                     "text_style": s0["text_style"] if s0["text"] else None, "text_pos": s0["text_pos"],
                                     "frame0_big": bool(s0["text"] and s0["text_style"] == "big")})
                    log(f"biến thể {os.path.basename(vname)} xong ({vT:.1f}s)")
                except ReelError as e:
                    log(f"biến thể h{hi + 2} lỗi: {e}"); variants.append({"file": os.path.basename(vname), "error": str(e)}); errs.append(f"h{hi + 2}: {e}")

        st = stats(scenes, fps, tts_info, music, cap, max_shot)
        s0 = scenes[0]
        st.update({"size": [W, H], "fps": fps, "lang": lang, "hook_frame0": bool(s0["text"] or (s0["say"] and cap.get("mode") != "none")),
                   "font": fc_cap.label, "loudness_in_lufs": lufs_in, "variants": variants, "out": os.path.basename(out),
                   "tts_detail": {"tried": tts_info.get("tried", []), "errors": tts_info.get("errors", {})}})
        if not st["hook_frame0"]: log("cảnh báo: frame 0 không có chữ/lời hook (cảnh 1 thiếu 'text' và 'say')")
        json.dump(st, open(os.path.join(odir, "render.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        if errs:
            raise ReelError("kiểm cuối không đạt: " + "; ".join(errs), 4)
        print(json.dumps({"out": out, "duration": st["duration"], "variants": [v["file"] for v in variants if "error" not in v],
                          "srt": base + ".srt", "contact": contact, "render": os.path.join(odir, "render.json"),
                          "tts": st["tts"], "flags": st["flags"]}, ensure_ascii=False))
        log(f"xong {os.path.basename(out)} {st['duration']:.1f}s · flags: {', '.join(st['flags']) or 'không'}")
        return 0
    finally:
        if os.environ.get("REEL_KEEP_TMP"): log(f"giữ thư mục tạm: {work}")
        else: shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
