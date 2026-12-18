"""Tải nguồn hình cho 1 kịch bản Behapy trước khi dựng (kho công khai nên không lưu video trong git).
python tai_nguon.py <kich_ban.json>
- Cảnh kho kho/<ten>.mp4: tải từ Mixkit theo mã trong kho-mixkit.txt (Mixkit Stock Video Free License).
- Clip sản phẩm clip/<ten>.mp4 (MUSE, chưa đăng): tải từ Drive theo secret BEHAPY_CLIP (mỗi dòng: <ten> <mã file Drive>).
  Thiếu secret thì cảnh đó dùng cảnh kho dự phòng ("kho") như cũ."""
import json, os, subprocess, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
kb = sys.argv[1]
base = os.path.dirname(kb)
spec = json.load(open(kb, encoding="utf-8"))


def tai(url, dst):
    try:
        open(dst, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read())
        return os.path.getsize(dst) > 10000
    except Exception as e:
        print("  lỗi tải", os.path.basename(dst), e)
        return False


can_kho, can_clip = set(), set()
for s in spec.get("canh", []):
    if s.get("clip"):
        can_clip.add(s["clip"])
    for e in [s] + s.get("nen", []) + s.get("ds", []) + s.get("tron", []):
        if e.get("kho"):
            (can_clip if e["kho"].startswith("clip/") else can_kho).add(e["kho"])

ma = {}
for line in open(os.path.join(base, "kho-mixkit.txt"), encoding="utf-8"):
    if "|" in line and not line.startswith("#"):
        a, b = line.strip().split("|", 1)
        ma[a] = b
for rel in sorted(can_kho):
    dst = os.path.join(base, rel)
    ten = os.path.splitext(os.path.basename(rel))[0]
    if os.path.exists(dst) or ten not in ma:
        print("kho", rel, "có sẵn" if os.path.exists(dst) else "::warning::chưa có mã Mixkit")
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    vid, tmp = ma[ten], f"/tmp/mk-{ma[ten]}.mp4"
    if tai(f"https://assets.mixkit.co/videos/{vid}/{vid}-720.mp4", tmp):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.5", "-i", tmp, "-t", "7", "-an", "-vf",
                        "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30",
                        "-c:v", "libx264", "-crf", "21", "-preset", "fast", dst], check=False)
        print("kho", rel, "ok")

drive = {}
for line in os.environ.get("BEHAPY_CLIP", "").splitlines():
    p = line.split()
    if len(p) == 2:
        drive[p[0]] = p[1]
for rel in sorted(can_clip):
    dst = os.path.join(base, rel)
    ten = os.path.splitext(os.path.basename(rel))[0]
    if os.path.exists(dst):
        continue
    if ten not in drive:
        print(f"::warning::clip {rel}: chưa có trong secret BEHAPY_CLIP, dùng cảnh kho dự phòng")
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    url = f"https://drive.usercontent.google.com/download?id={drive[ten]}&export=download&confirm=t"
    print("clip", rel, "ok" if tai(url, dst) else "lỗi")
