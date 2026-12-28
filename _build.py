"""Run python _build.py ../twin/career_profile.json."""

import json
import sys
from html import escape as e
from pathlib import Path

# Suneet_Abraham_Resume.pdf is a separately maintained, approved download.
if not Path("Suneet_Abraham_Resume.pdf").is_file():
    raise FileNotFoundError("Missing portfolio résumé: Suneet_Abraham_Resume.pdf")

source = Path(sys.argv[1])
p = json.loads(source.read_text(encoding="utf-8"))
assert len(p["projects"]) == 11 and len(p["metrics"]) == 6
assert all(num in str(p["experience"]) for num, *_ in p["metrics"][:-1])
name, url = p["name"], p["portfolio"]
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
