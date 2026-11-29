"""Redraw the final report figures from the joint dev run (Python + Pillow).

Run: python scripts/final_figures.py
PNG figures are written to reports/final/figures. Fonts can be changed with FIGURE_FONT_DIR.
"""
from pathlib import Path
import json
import os
import zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/final/figures"
ARCHIVE = ROOT / "outputs/experiments/joint_training/runs/joint_full_plain_seed42/comparison/dev_results.zip"
NAVY, BLUE, TEAL, INK, LINE = "#18365A", "#22639C", "#14746B", "#172A3D", "#CBD7DF"
FONT_DIR = Path(os.getenv("FIGURE_FONT_DIR", "C:/Windows/Fonts"))


def font(size, bold=False):
    for face in (("arialbd.ttf" if bold else "arial.ttf"), ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")):
        for path in (FONT_DIR / face, Path(face)):
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                pass
    raise FileNotFoundError("Set FIGURE_FONT_DIR to a directory containing Arial or DejaVu Sans.")


def number(x):
    return f"{x:.2f}".replace(".", ",")


def chart(size):
    im = Image.new("RGB", size, "white")
    return im, ImageDraw.Draw(im)


def label(d, xy, s, size=32, color=INK, bold=False, anchor="lm"):
    d.text(xy, s, font=font(size, bold), fill=color, anchor=anchor)


def flow():
    im, d = chart((1480, 460))
    for i, (head, desc) in enumerate((
            ("Câu và miền", "Prompt gốc"), ("FLAN-T5-base", "Sinh A, C, O, VA"),
            ("BM25", "Xét sửa Attribute"), ("Hồi quy VA", "Dùng Category sau BM25"))):
        x = 15 + i * 376
        d.rounded_rectangle((x, 100, x+320, 293), radius=15, fill="#EDF5F7" if i==3 else "#F1F5FA", outline=TEAL if i==3 else BLUE, width=4)
        label(d, (x+160, 175), head, 37, NAVY, True, "mm")
        label(d, (x+160, 235), desc, 23, INK, anchor="mm")
        if i<3:
            d.line((x+322, 197, x+363, 197), fill=INK, width=4)
            d.polygon([(x+363,197),(x+348,188),(x+348,206)],fill=INK)
    label(d,(925,355),"B kết thúc ở đây",28,BLUE,True,"mm")
    label(d,(1303,355),"I thay hai số VA",28,TEAL,True,"mm")
    im.save(OUT/"pipeline.png")


def domain_chart(scores):
    im,d=chart((1480,620))
    systems=[("b_single","B riêng"),("i_single","I riêng"),("b_joint","B chung"),("i_joint","I chung")]
    for i,domain in enumerate(("laptop","restaurant")):
        ox=230+i*659
        label(d,(ox+180,53),domain.title(),39,NAVY,True,"mm")
        for n in (0,20,40,60,80):
            x=ox+n*5.7
            d.line((x,107,x,481), fill=LINE,width=2)
            label(d,(x,523),str(n),25,INK,anchor="mm")
        for j,(key,name) in enumerate(systems):
            y=128+92*j
            value=100*scores[domain]["systems"][key]["cF1"]
            if i==0: label(d,(18,y+24),name,34)
            d.rectangle((ox,y,ox+value*5.7,y+47),fill=TEAL if key.startswith("i_") else BLUE)
            label(d,(ox+value*5.7+10,y+24),number(value),30,INK,True)
    label(d,(740,581),"cF1 trên dev, thang 100",29,INK,anchor="mm")
    im.save(OUT/"domain_scores.png")


def intervals(scores):
    im,d=chart((1480,510))
    left=370; x=lambda v:left+(v+3.5)*119
    for n in range(-3,6):
        pos=x(n);d.line((pos,60,pos,369),fill=INK if n==0 else LINE,width=4 if n==0 else 2)
        label(d,(pos,407),f"{n:+d}" if n else "0",27,anchor="mm")
    for i,(dom,name) in enumerate((("laptop","Laptop"),("restaurant","Restaurant"),("micro","Gộp 400 câu"))):
        stats=scores[dom]["contrasts"]["i_joint_minus_i_single"]
        v=stats["delta_cf1_points"];a,b=stats["paired_review_ci95_points"];y=115+i*100
        label(d,(22,y),name,33,INK,True);d.line((x(a),y,x(b),y),fill=BLUE,width=8)
        for e in (a,b):d.line((x(e),y-12,x(e),y+12),fill=BLUE,width=5)
        d.ellipse((x(v)-11,y-11,x(v)+11,y+11),fill=TEAL)
        label(d,(x(v),y-33),("+" if v>0 else "")+number(v),27,TEAL,True,"mm")
    label(d,(855,469),"Chênh lệch cF1 (điểm) của I chung so với I riêng",29,anchor="mm")
    im.save(OUT/"joint_intervals.png")


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    if ARCHIVE.is_file():
        with zipfile.ZipFile(ARCHIVE) as z:
            scores=json.loads(z.read("metrics.json"))["scores"]
    else:
        scores=json.loads((OUT.parent / "dev_metrics.json").read_text(encoding="utf-8"))["scores"]
    flow()
    domain_chart(scores)
    intervals(scores)
