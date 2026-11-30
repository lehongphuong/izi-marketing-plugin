#!/usr/bin/env python3
"""make-short.py — dựng video ngắn dọc (1080×1920) từ ảnh chụp app + lời đọc + phụ đề, chỉ cần ffmpeg (+ edge-tts cho giọng đọc).

Dùng:  python3 mkt/bin/video/make-short.py scenes.json out.mp4
scenes.json:
{
  "size": "1080x1920", "fps": 30,
  "voice": "vi-VN-HoaiMyNeural",          # edge-tts voice; en: en-US-AriaNeural, en-US-GuyNeural; vi nam: vi-VN-NamMinhNeural
  "rate": "+8%",                            # tốc độ đọc
  "music": "mkt/assets/music/bg.mp3",       # tuỳ chọn, nhạc nền (nhỏ -18dB), phải có giấy phép
  "font": "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",   # font có tiếng Việt; Linux: /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
  "style": "zoom",                          # zoom | pan | static  — chuyển động ảnh (đổi theo clip để không nhàm)
  "caption_pos": "center",                  # center | bottom | top
  "accent": "#FF6B35",                      # màu viền caption
  "scenes": [
    {"image": "qa/evidence/screens/mobile/home.png", "text": "Bạn mất 45 phút mỗi ngày chỉ để ghi toạ độ ảnh?", "narration": "Bạn có mất 45 phút mỗi ngày chỉ để ghi toạ độ ảnh không?", "dur": 2.5},
    {"image": "…", "text": "…", "narration": "…"}
  ]
}
Mỗi cảnh: dur = max(dur, độ dài lời đọc + 0.4s). Cảnh không có narration → dùng dur. Ảnh ngang được pad mờ cho vừa khung dọc.
Xuất thêm out.srt (phụ đề) và out.txt (kịch bản) cạnh file mp4. Luôn in JSON tóm tắt cuối cùng.
"""
import json, os, subprocess, sys, tempfile, textwrap, shutil, math

def sh(cmd, check=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.stderr.write(r.stderr[-2000:]); sys.exit("lỗi: " + " ".join(cmd[:3]))
    return r

def dur_of(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    try: return float(r.stdout.strip())
    except Exception: return 0.0

def tts(text, voice, rate, out):
    exe = shutil.which("edge-tts")
    if exe: cmd = [exe, "--voice", voice, "--rate", rate, "--text", text, "--write-media", out]
    else: cmd = [sys.executable, "-m", "edge_tts", "--voice", voice, "--rate", rate, "--text", text, "--write-media", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0

def esc(s):  # drawtext escape
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
    W, Hh = [int(x) for x in spec.get("size", "1080x1920").split("x")]
    fps = int(spec.get("fps", 30)); voice = spec.get("voice", "vi-VN-HoaiMyNeural"); rate = spec.get("rate", "+5%")
    font = spec.get("font") or next((f for f in [
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"] if os.path.exists(f)), None)
    style = spec.get("style", "zoom"); pos = spec.get("caption_pos", "center"); accent = spec.get("accent", "#FF6B35")
    tmp = tempfile.mkdtemp(prefix="short-"); clips = []; srt = []; t0 = 0.0; script = []
    for i, sc in enumerate(spec["scenes"]):
        img = sc["image"]; text = sc.get("text", ""); nar = sc.get("narration") or ""
        d = float(sc.get("dur", 2.5)); audio = None
        if nar:
            a = os.path.join(tmp, f"v{i}.mp3")
            if tts(nar, voice, rate, a): audio = a; d = max(d, dur_of(a) + 0.4)
            else: sys.stderr.write(f"cảnh {i}: không tạo được giọng đọc (cài: pip install edge-tts) — dùng dur\n")
        frames = int(d * fps)
        # chuyển động
        if style == "zoom": zp = f"zoompan=z='min(zoom+0.0008,1.12)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{Hh}:fps={fps}"
        elif style == "pan": zp = f"zoompan=z='1.1':d={frames}:x='(iw-iw/zoom)*on/{frames}':y='ih/2-(ih/zoom/2)':s={W}x{Hh}:fps={fps}"
        else: zp = f"scale={W}:{Hh},fps={fps}"
        # nền mờ + ảnh vừa khung
        vf = (f"[0:v]scale={W}:{Hh}:force_original_aspect_ratio=increase,crop={W}:{Hh},boxblur=20:5[bg];"
              f"[0:v]scale={W}:{Hh}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,{zp}")
        if text and font:
            lines = textwrap.wrap(text, width=22)[:4]
            tf = os.path.join(tmp, f"t{i}.txt"); open(tf, "w", encoding="utf-8").write("\n".join(lines))
            y = {"center": "(h-text_h)/2", "bottom": "h-text_h-260", "top": "200"}[pos]
            vf += (f",drawtext=fontfile='{font}':textfile='{tf}':fontsize=64:fontcolor=white:borderw=4:bordercolor=black"
                   f":line_spacing=12:x=(w-text_w)/2:y={y}:box=1:boxcolor=black@0.35:boxborderw=24")
        vf += "[v]"
        clip = os.path.join(tmp, f"c{i}.mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", img]
        cmd += ["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        cmd += ["-filter_complex", vf, "-map", "[v]", "-map", "1:a", "-t", f"{d:.2f}", "-r", str(fps), "-pix_fmt", "yuv420p",
                "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-ar", "44100", "-shortest", clip]
        sh(cmd); clips.append(clip)
        srt.append(f"{len(srt)+1}\n{fmt(t0)} --> {fmt(t0+d)}\n{text}\n"); script.append(f"[{t0:5.1f}s] {text}  ({nar})"); t0 += d
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
    joined = os.path.join(tmp, "joined.mp4")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    music = spec.get("music")
    if music and os.path.exists(music):
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-stream_loop", "-1", "-i", music, "-filter_complex",
            "[1:a]volume=-18dB[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-shortest", out])
    else: shutil.copy(joined, out)
    base = os.path.splitext(out)[0]
    open(base + ".srt", "w", encoding="utf-8").write("\n".join(srt)); open(base + ".txt", "w", encoding="utf-8").write("\n".join(script))
    shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({"out": out, "duration_s": round(t0, 1), "scenes": len(clips), "srt": base + ".srt", "font": font}, ensure_ascii=False))

def fmt(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

if __name__ == "__main__": main()
