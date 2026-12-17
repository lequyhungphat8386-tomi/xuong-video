"""Lấy video kho miễn phí từ Mixkit (Mixkit Free License, dùng thương mại được, không cần ghi nguồn).
python lay_kho_mixkit.py <kho.txt> <thu-muc-ra>   (mỗi dòng: ten|tu-khoa-mixkit)"""
import json, os, re, subprocess, sys, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
credits = {}
for line in open(src, encoding="utf-8"):
    if "|" not in line:
        continue
    ten, q = [x.strip() for x in line.split("|", 1)]
    if any(f.startswith(ten + "-") and f.endswith(".mp4") for f in os.listdir(out)):
        continue
    url = f"https://mixkit.co/free-stock-video/{q}/"
    try:
        html = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")
    except Exception as e:
        print(ten, "lỗi trang:", e); continue
    ids = list(dict.fromkeys(re.findall(r"assets\.mixkit\.co/videos/(\d+)/\1-", html)))
    print(ten, q, "tìm thấy", len(ids))
    k = 0
    for vid in ids[:12]:
        if k >= 3:
            break
        mp4 = f"https://assets.mixkit.co/videos/{vid}/{vid}-720.mp4"
        tmp = f"/tmp/{vid}.mp4"
        try:
            open(tmp, "wb").write(urllib.request.urlopen(urllib.request.Request(mp4, headers=UA), timeout=60).read())
        except Exception as e:
            print("  bỏ", vid, e); continue
        k += 1
        dst = os.path.join(out, f"{ten}-{k}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.5", "-i", tmp, "-t", "7", "-an", "-vf",
                        "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30",
                        "-c:v", "libx264", "-crf", "21", "-preset", "fast", dst], check=False)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", dst, "-frames:v", "1", "-vf", "scale=180:-1",
                        dst[:-4] + ".jpg"], check=False)
        credits[f"{ten}-{k}"] = {"mixkit_id": vid, "page": url, "license": "Mixkit Stock Video Free License"}
        os.remove(tmp)
cp = os.path.join(out, "credits.json")
old = json.load(open(cp)) if os.path.exists(cp) else {}
old.update(credits)
json.dump(old, open(cp, "w"), indent=1)
