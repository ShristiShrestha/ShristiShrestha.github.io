"""Generate an ATS-friendly, single-column PDF resume from the portfolio's _data files
plus scripts/resume_extra.json (hand-written publication summaries, since the raw
problem/solution/data/results fields are academic-length, not resume-length)."""

# RUN python3 scripts/make_resume.py

import json
import os
from itertools import groupby

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, HRFlowable

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "_data")
OUT = os.path.join(ROOT, "public", "Shristi_Shrestha_Resume_ATS.pdf")


def load_data(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def clean(text):
    return (text or "").replace("''", "&quot;").replace(chr(8220), "&quot;").replace(chr(8221), "&quot;")


def display_url(url):
    """Strip the scheme/www/trailing slash so the URL itself is readable on a printed
    page, not just clickable in a PDF viewer."""
    u = (url or "").replace("https://", "").replace("http://", "")
    if u.startswith("www."):
        u = u[4:]
    return u.rstrip("/")


publications = load_data("publications.json")
education = load_data("education.json")
teaching = load_data("teaching.json")
skills = load_data("technical_skills.json")
contact = load_data("contact.json")
work = load_data("work.json")

with open(os.path.join(os.path.dirname(__file__), "resume_extra.json"), encoding="utf-8") as f:
    extra = json.load(f)
pub_summaries = extra["publication_summaries"]
skills = extra.get("technical_skills") or skills
teaching_extra = extra.get("teaching")
professional_services = extra.get("professional_services") or []

work_experience = [
    {"company": company, "roles": rows}
    for company, rows in (
        (c, list(g)) for c, g in groupby(work, key=lambda r: r.get("company", ""))
    )
]

contact_by_alt = {c["alt"]: c["url"] for c in contact}

styles = getSampleStyleSheet()

name_style = ParagraphStyle(
    "Name", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=18, leading=21, spaceAfter=1, alignment=TA_LEFT,
)
title_style = ParagraphStyle(
    "JobTitle", parent=styles["Normal"], fontName="Helvetica",
    fontSize=10.3, leading=12.5, spaceAfter=3,
)
contact_style = ParagraphStyle(
    "Contact", parent=styles["Normal"], fontName="Helvetica",
    fontSize=9, leading=11.5, textColor="#333333", spaceAfter=6,
)
section_style = ParagraphStyle(
    "Section", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=10.5, leading=12.5, spaceBefore=8, spaceAfter=3,
    textColor="#111111",
)
body_style = ParagraphStyle(
    "Body", parent=styles["Normal"], fontName="Helvetica",
    fontSize=9, leading=11.7, spaceAfter=3,
)
bold_body_style = ParagraphStyle(
    "BoldBody", parent=body_style, fontName="Helvetica-Bold", spaceAfter=1,
)
bullet_style = ParagraphStyle(
    "Bullet", parent=body_style, spaceAfter=4, leftIndent=12, firstLineIndent=-12,
)
meta_style = ParagraphStyle(
    "Meta", parent=body_style, fontName="Helvetica-Oblique",
    textColor="#444444", spaceAfter=3,
)
role_header_style = ParagraphStyle(
    "RoleHeader", parent=body_style, fontName="Helvetica-Bold", spaceAfter=1, spaceBefore=3,
)

doc = SimpleDocTemplate(
    OUT, pagesize=LETTER,
    leftMargin=0.65 * inch, rightMargin=0.65 * inch,
    topMargin=0.45 * inch, bottomMargin=0.45 * inch,
    title="Shristi Shrestha - Resume", author="Shristi Shrestha",
)

story = []

# --- Header ---
story.append(Paragraph("Shristi Shrestha", name_style))
story.append(Paragraph(
    "PhD Candidate, Computer Science and Engineering, Louisiana State University",
    title_style,
))
linkedin_url = contact_by_alt.get("Linkedin", "")
github_url = contact_by_alt.get("GitHub", "")
scholar_url = contact_by_alt.get("Google Scholar", "")
contact_line = (
    "Baton Rouge, LA &nbsp;|&nbsp; sshre35@lsu.edu &nbsp;|&nbsp; "
    f'<link href="{linkedin_url}">{display_url(linkedin_url)}</link> &nbsp;|&nbsp; '
    f'<link href="{github_url}">{display_url(github_url)}</link> &nbsp;|&nbsp; '
    f'<link href="{scholar_url}">{display_url(scholar_url)}</link>'
)
story.append(Paragraph(contact_line, contact_style))
story.append(HRFlowable(width="100%", thickness=1, color="#999999", spaceAfter=5))

# --- Summary ---
story.append(Paragraph("SUMMARY", section_style))
story.append(Paragraph(
    "PhD Candidate and former software developer researching how Large Language Models (LLMs) "
    "can address the needs of mobile app users and developers. I apply NLP, qualitative "
    "analysis, and statistical methods to app store policy, user feedback, and developer "
    "workflows. I am a co-author of 5 peer-reviewed publications (ACM TOSEM, IEEE Software, ASE Journal) "
    "with prior industry experience in building production web and mobile applications.",
    body_style,
))

# --- Technical Skills ---
story.append(Paragraph("TECHNICAL SKILLS", section_style))
for s in skills:
    story.append(Paragraph(f'<b>{s["title"]}:</b> {s["values"].strip()}', body_style))

# --- Publications ---
story.append(Paragraph("PUBLICATIONS", section_style))
for p in publications:
    authors = "".join(p.get("authors", [])).strip().rstrip(",")
    authors = authors.replace("S. Shrestha", "<b>S. Shrestha</b>")
    venue = (p.get("venue") or "").strip()
    venue_bold = (p.get("venue_bold") or "").strip()
    venue_full = " ".join([v for v in [venue, venue_bold] if v])
    summary = pub_summaries.get(p["title"], "")
    line = (
        f'&bull;&nbsp;&nbsp;<b>{p["title"]}</b><br/>'
        f'{authors}. <i>{venue_full}</i>, {p.get("year","")}.'
    )
    if summary:
        line += f'<br/>{clean(summary)}'
    story.append(Paragraph(line, bullet_style))


# --- Professional Experience ---
story.append(Paragraph("PROFESSIONAL EXPERIENCE", section_style))
for w in work_experience:
    story.append(Paragraph(w["company"], bold_body_style))
    for r in w["roles"]:
        impact = r.get("impact", "").strip().strip("()")
        role_line = f'{r["position"]} &nbsp;|&nbsp; {r.get("duration","")}'
        if impact:
            role_line += f' <i>({impact})</i>'
        story.append(Paragraph(role_line, role_header_style))
        highlights = r.get("highlights")
        if highlights:
            for h in highlights:
                story.append(Paragraph(f'&bull;&nbsp;&nbsp;{clean(h)}', bullet_style))
        elif r.get("description"):
            story.append(Paragraph(clean(r["description"]), body_style))

# --- Education ---
story.append(Paragraph("EDUCATION", section_style))
for e in education:
    line = f'{e.get("position","")}, {e.get("university","")}'
    story.append(Paragraph(line, bold_body_style))
    gpa = (e.get("gpa") or "").strip()
    meta_bits = []
    if e.get("location"):
        meta_bits.append(e["location"])
    if e.get("duration"):
        meta_bits.append(e["duration"])
    if gpa:
        meta_bits.append(f"GPA: {gpa}")
    story.append(Paragraph(" &nbsp;|&nbsp; ".join(meta_bits), meta_style))
    if e.get("more"):
        story.append(Paragraph(clean(e["more"]), body_style))

# --- Teaching Experience ---
story.append(Paragraph("TEACHING EXPERIENCE", section_style))
story.append(Paragraph("Louisiana State University", bold_body_style))
if teaching_extra:
    for t in teaching_extra:
        label = f'{t.get("position","")} &nbsp;|&nbsp; {t.get("duration","")}'
        story.append(Paragraph(label, role_header_style))
        for h in t.get("highlights", []):
            story.append(Paragraph(f'&bull;&nbsp;&nbsp;{clean(h)}', bullet_style))
else:
    for t in teaching:
        label = f'{t.get("position","")} <i>({t.get("impact","").strip("()")})</i>'.strip()
        story.append(Paragraph(label, role_header_style))
        story.append(Paragraph(clean(t.get("description", "")), body_style))

# --- Professional Services ---
if professional_services:
    story.append(Paragraph("PROFESSIONAL SERVICE", section_style))
    for group in professional_services:
        story.append(Paragraph(group.get("role", ""), bold_body_style))
        for v in group.get("venues", []):
            story.append(Paragraph(f'&bull;&nbsp;&nbsp;{clean(v)}', bullet_style))

doc.build(story)
print("Wrote", OUT)
