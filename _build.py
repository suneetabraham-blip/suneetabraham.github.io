"""Run python _build.py ../twin/career_profile.json with reportlab installed."""

import json
import sys
from html import escape as e
from pathlib import Path

from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

source = Path(sys.argv[1])
p = json.loads(source.read_text(encoding="utf-8"))
assert len(p["projects"]) == 11 and len(p["metrics"]) == 6
assert all(num in str(p["experience"]) for num, *_ in p["metrics"][:-1])
name, email, url = p["name"], p["email"], p["portfolio"]
title = e(name) + " · Analytics Leadership, Business Strategy &amp; Applied AI"
description = e(p["summary"])
meta = f'''<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}preview.png">
<meta name="twitter:card" content="summary_large_image">'''

layout = Path("_layout.html").read_text().replace("@meta@", meta)


def rows():
    for i in [0, 5, 7, 1, 2, 3, 4, 6, 8, 9, 10]:
        group, name, tools, problem, action, result, org = map(e, p["projects"][i])
        key = group.split()[0]
        demo = '<button class="ask">Ask my AI twin ↗</button>' if i == 1 else ""
        yield f'''<details class="case" data-group="{key}">
  <summary><div class="art"><canvas data-art="{i % 3}" aria-hidden="true"></canvas></div>
  <div><small>{org} &nbsp; / &nbsp; {tools}</small><h3>{name}</h3><p>{result}</p></div><span class="plus"></span></summary>
  <div class="story"><p>{problem}</p><p>{action}</p>{demo}</div></details>'''


def jobs():
    for j in p["experience"]:
        yield f"""<details class="job"><summary><time>{j["dates"]}</time><div><h3>{e(j["employer"])}</h3><p>{e(j["title"])}</p></div><span class="plus"></span></summary>
  <div class="story"><small>{e(j["scope"])}</small><ul>{"".join("<li>" + e(t) + "</li>" for t in j["bullets"])}</ul></div></details>"""


def blocks():
    for k, v in p["skills"].items():
        yield f"<div><strong>{e(k)}</strong><p>{e(' · '.join(v))}</p></div>"


def degrees():
    for school, degree, dates in p["education"]:
        yield f"<p><strong>{e(school)}</strong><br>{e(degree)}<br>{dates}</p>"
    yield (
        "<p><strong>Certifications</strong><br>"
        + e(" · ".join(p["certifications"]))
        + "</p>"
    )


for k, v in {
    "cases": rows(),
    "jobs": jobs(),
    "skills": blocks(),
    "education": degrees(),
    "about": ("<p>" + e(t) + "</p>" for t in p["about"]),
    "stats": (
        f"<div><b>{num}</b><span>{label}</span></div>"
        for num, label, _ in [p["metrics"][i] for i in [0, 2, 3, 4]]
    ),
}.items():
    layout = layout.replace("@" + k + "@", "\n".join(v))
for k in ["name", "email", "linkedin", "interests", "location"]:
    layout = layout.replace("@" + k + "@", e(p[k]))
Path("index.html").write_text(layout)

# A single, text-selectable US Letter page with live links.
pdf = Canvas("Suneet-Abraham.pdf", pagesize=(612, 792), invariant=1)
pdf.setTitle(name + " | Analytics and Applied AI")
pdf.setAuthor(name)
ink, accent = "#122039", "#00695e"
y = 758


def line(text, size=10, bold=False, color=ink, gap=3):
    global y
    para = Paragraph(
        e(text),
        ParagraphStyle(
            "body",
            fontName="Helvetica-Bold" if bold else "Helvetica",
            fontSize=size,
            leading=size * 1.2,
            textColor=color,
        ),
    )
    height = para.wrap(536, 800)[1]
    y -= height
    para.drawOn(pdf, 38, y)
    y -= gap


def label(text):
    global y
    y -= 5
    pdf.setStrokeColor("#b3c8c8")
    pdf.line(38, y, 574, y)
    y -= 5
    line(text.upper(), 10, True, accent, 4)


line(name, 23, True)
line(
    "Analytics leadership   /   Business strategy   /   Applied AI", 12, True, accent, 5
)
line("   |   ".join([p["location"], p["relocation"], email]), 10)
for x, link, caption in [
    (38, url, "Portfolio"),
    (105, p["linkedin"], "LinkedIn"),
    (170, "mailto:" + email, "Email"),
]:
    pdf.setFillColor(accent)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(x, y - 10, caption)
    pdf.linkURL(link, (x, y - 13, x + 55, y + 1))
y -= 17
line(p["summary"])
label("Experience")
for job in p["experience"]:
    pdf.setFont("Helvetica", 9)
    pdf.setFillColor(accent)
    pdf.drawRightString(574, y - 10, job["dates"])
    line(job["employer"] + "  /  " + job["title"], 10.5, True)
    for bullet in job["bullets"]:
        line("•  " + bullet, 10.1, gap=3.5)
    y -= 3
label("Personal project")
line("AI twin  |  " + p["projects"][1][4], 10)
label("Education and certifications")
for school, degree, dates in p["education"]:
    line(f"{school}  |  {degree}  |  {dates}", 9.5)
line("  ·  ".join(p["certifications"]), 9.5)
label("Selected tools and methods")
line(
    "  ·  ".join(
        p["skills"]["Programming & Data"]
        + p["skills"]["Applied AI"]
        + p["skills"]["Experimentation"]
    ),
    9.5,
)
print("Bottom margin", y)
assert y >= 24
pdf.save()
