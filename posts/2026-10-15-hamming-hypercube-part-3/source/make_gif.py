"""Render sweep_NN.svg frames at 1x with headless Chrome and assemble sweep.gif (part 2's pacing)."""
import glob, subprocess, os
from PIL import Image
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
frames = sorted(glob.glob("sweep_[0-9][0-9].svg"))
imgs = []
for f in frames:
    svg = open(f).read()
    w, h = int(svg.split("width='")[1].split("'")[0]), int(float(svg.split("height='")[1].split("'")[0]))
    html = f[:-4] + ".html"
    open(html, "w").write(f"<html><body style='margin:0'>{svg}</body></html>")
    png = os.path.abspath(f[:-4] + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                    f"--screenshot={png}", "file://" + os.path.abspath(html)], capture_output=True)
    imgs.append(Image.open(png).convert("RGB"))
    os.remove(html)
pal = [im.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for im in imgs]
durations = [4000] + [2600] * (len(pal) - 2) + [6000]
pal[0].save("../figures/sweep.gif", save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True)
pal[-1].convert("RGB").save("../figures/sweep_final.png")
for f in frames:
    os.remove(f[:-4] + ".png")
print(len(pal), "frames ->", os.path.getsize("../figures/sweep.gif") // 1024, "KB")
