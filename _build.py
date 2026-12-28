"""Run python _build.py ../twin/career_profile.json with reportlab installed."""
import json
import sys
from html import escape as e
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

source = Path(sys.argv[1])
p = json.loads(source.read_text(encoding='utf-8'))
assert len(p['projects']) == 11 and len(p['metrics']) == 6
assert all(num in str(p['experience']) for num, *_ in p['metrics'][:-1])
name, email, url = p['name'], p['email'], p['portfolio']
title = e(name) + ' · Analytics Leadership, Business Strategy &amp; Applied AI'
description = e(p['summary'])
meta = f'''<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}preview.png">
<meta name="twitter:card" content="summary_large_image">'''
headline = e(p['headline'])
for term in ['analytics products','AI solutions']:
    headline = headline.replace(term, f'<span class="highlight">{term}</span>')
html = f'''<section class="hero">
<p class="hello">{e(p['location'])} · {e(p['relocation'])}</p>
<h1>{e(name)}.</h1>
<h2>{headline}</h2>
<p class="intro">{description}</p>
<div class="cta"><a href="#projects" class="btn primary">See featured work →</a>
<a href="Suneet-Abraham.pdf" download class="btn ghost">Download résumé ↓</a></div>
<div class="stats">'''
for num, label, ctx in p['metrics']:
    html += f'<div class="stat"><div class="num">{e(num)}</div><div class="label">{e(label)}</div><div class="ctx">{e(ctx)}</div></div>\n'
html += '</div></section>'

def section(key, number, heading, cls=''):
    return f'<section id="{key}" class="content reveal {cls}"><div class="section-header"><span class="section-num">0{number}.</span><h3>{heading}</h3></div>\n'

html += section('about',1,'About') + '<div class="about-text">'
html += ''.join(f'<p>{e(text)}</p>' for text in p['about']) + '</div></section>'
html += section('work',2,'Experience','experience')
for job in p['experience']:
    html += f'''<article class="role"><div class="role-head">
<div class="role-title">{e(job["title"])} <span class="company">@ {e(job["employer"])}</span></div>
<div class="role-dates">{job["dates"]}</div></div>
<div class="role-loc">{e(job["scope"])}</div><ul class="role-bullets">'''
    html += ''.join(f'<li>{e(t)}</li>' for t in job['bullets']) + '</ul></article>\n'
html += '</section>' + section('projects',3,'Featured projects')
groups = list(dict.fromkeys(row[0] for row in p['projects']))
html += '<div class="filters" role="group" aria-label="Filter projects"><button data-group="all" aria-pressed="true">All projects</button>'
for i, group in enumerate(groups):
    html += f'<button data-group="{i}" aria-pressed="false">{e(group)}</button>'
html += '</div><div class="projects">'
for group, project, stack, problem, solution, result, affiliation in p['projects']:
    html += f'''<article class="project" data-group="{groups.index(group)}">
<div class="project-tag">{e(affiliation)} · {e(stack)}</div>
<h4>{e(project)}</h4><p>{e(problem)}</p>
<details><summary>How I built it</summary><p>{e(solution)}</p></details>
<div class="impact"><span class="dot"></span><span class="label">Impact</span><span class="value">{e(result)}</span></div>'''
    if project == 'My AI twin':
        html += '<button id="demo">Ask my AI twin →</button>'
    html += '</article>\n'

def tags(heading, values):
    items = ''.join(f'<span class="tag">{e(v)}</span>' for v in values)
    return f'<div class="skills-group"><h5>{e(heading)}</h5><div class="tag-cloud">{items}</div></div>\n'

html += '</div></section>' + section('skills',4,'Skills &amp; tools')
html += ''.join(tags(k,v) for k,v in p['skills'].items())
html += '</section>' + section('education',5,'Education &amp; certifications','experience')
for school, degree, dates in p['education']:
    html += f'<div class="role"><div class="role-head"><div class="role-title">{e(school)}</div><div class="role-dates">{dates}</div></div><div class="role-loc">{e(degree)}</div></div>'
html += tags('Certifications',p['certifications']) + '</section>'
page = Path('_layout.html').read_text()
for key, value in dict(META=meta, PROFILE=html, INTERESTS=e(p['interests']), EMAIL=email, LINKEDIN=p['linkedin']).items():
    marker = '<!--' + key + '-->'
    assert marker in page
    page = page.replace(marker, value)
Path('index.html').write_text(page)

# A single, text-selectable US Letter page with live links.
pdf = Canvas('Suneet-Abraham.pdf', pagesize=(612,792), invariant=1)
pdf.setTitle(name + ' | Analytics and Applied AI')
pdf.setAuthor(name)
ink, accent = '#122039', '#00695e'
y = 758
def line(text, size=10, bold=False, color=ink, gap=3):
    global y
    para = Paragraph(e(text), ParagraphStyle('body',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.2,textColor=color))
    height = para.wrap(536,800)[1]
    y -= height
    para.drawOn(pdf,38,y)
    y -= gap

def label(text):
    global y
    y -= 5
    pdf.setStrokeColor('#b3c8c8')
    pdf.line(38,y,574,y)
    y -= 5
    line(text.upper(),10,True,accent,4)

line(name,23,True)
line('Analytics leadership   /   Business strategy   /   Applied AI',12,True,accent,5)
line('   |   '.join([p['location'],p['relocation'],email]),10)
for x, link, caption in [(38,url,'Portfolio'),(105,p['linkedin'],'LinkedIn'),(170,'mailto:'+email,'Email')]:
    pdf.setFillColor(accent)
    pdf.setFont('Helvetica-Bold',10)
    pdf.drawString(x,y-10,caption)
    pdf.linkURL(link,(x,y-13,x+55,y+1))
y -= 17
line(p['summary'])
label('Experience')
for job in p['experience']:
    pdf.setFont('Helvetica',9)
    pdf.setFillColor(accent)
    pdf.drawRightString(574,y-10,job['dates'])
    line(job['employer']+'  /  '+job['title'],10.5,True)
    for bullet in job['bullets']:
        line('•  '+bullet,10.1,gap=4)
    y -= 3
label('Personal project')
line('AI twin  |  '+p['projects'][1][4],10)
label('Education and certifications')
for school, degree, dates in p['education']:
    line('  |  '.join([school,degree,dates]),9.5)
line('  ·  '.join(p['certifications']),9.5)
label('Selected tools and methods')
line('  ·  '.join(p['skills']['Programming & Data']+p['skills']['Applied AI']+p['skills']['Experimentation']),9.5)
print('Bottom margin',y)
assert y >= 24
pdf.save()
