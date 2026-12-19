"""Render results.json as a GitHub-compatible SVG, using only Python."""
import json
from pathlib import Path
from statistics import median

data = json.loads(Path("results.json").read_text())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 680" width="960" height="680">',
       '<title>Rattle and C ticket benchmark. Shorter bars are better.</title>',
       '<rect width="960" height="680" fill="#f7f6ef" rx="16"/>']


def label(x, y, value, size=20, weight=400, color="#162f38", align="start"):
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" '
               f'font-size="{size}" font-weight="{weight}" fill="{color}" '
               f'text-anchor="{align}">{value}</text>')


label(36, 50, "Rattle vs C", 34, 700)
label(923, 48, "GROUP TICKETS   /   x86-64 LINUX", 16, 700, "#48636b", "end")
label(36, 84, "Shorter is better. Each pair starts at zero and has its own scale.", 19)
metrics = [("build_ms", "Build and link"), ("http_ms", "Local HTTP request"),
           ("batch_ms", "20 million quotes"), ("bytes", "Executable size")]
for i, (key, title) in enumerate(metrics):
    y = 118 + i * 128
    svg.append(f'<path d="M36 {y}h888" stroke="#c2cfc9"/>')
    timings = key != "bytes"
    values = [median(s) if timings else s for s in (data[key]["c"], data[key]["rt"])]
    label(36, y + 52, title, 21, 700)
    note = f'Median of {len(data[key]["c"])} runs' if timings else "On disk"
    label(36, y + 81, note, 17, 400, "#48636b")
    for j, (name, color) in enumerate([("C", "#3858a6"), ("Rattle", "#007563")]):
        pos = y + 29 + j * 43
        label(340, pos + 19, name, 18, 700, color, "end")
        width = 386 * values[j] / max(values)
        svg.append(f'<rect x="358" y="{pos}" width="{width:.2f}" height="25" rx="3" fill="{color}"/>')
        value = f"{values[j]:,.2f} ms" if timings else f"{values[j]:,} bytes"
        label(924, pos + 20, value, 19, 700, align="end")
label(36, 655, "Both workers use -O3. Rattle builds skip proofs. HTTP includes process startup.", 17)
Path("chart.svg").write_text("\n".join(svg + ["</svg>"]) + "\n")
