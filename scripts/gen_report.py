"""Build report/report.pdf from matrix/masvs_matrix.yml and apps/*/findings.yml.
Usage: py -3.10 scripts/gen_report.py
The PDF is generated output (gitignored, not committed); CI builds and
validates it fresh on every push.
"""
import sys
from pathlib import Path

import yaml
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
styles = getSampleStyleSheet()
H1, H2, H3, BODY = styles["Heading1"], styles["Heading2"], styles["Heading3"], styles["BodyText"]
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8, leading=10)


def load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf8"))


def p(text, style=BODY):
    return Paragraph(str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), style)


def findings_of(d):
    """Normalise the two findings.yml shapes (vulnerable-app vs crackme) to one list."""
    out = list(d.get("findings") or [])
    for x in d.get("protections_observed") or []:
        x = dict(x)
        x.setdefault("title", x.get("title"))
        x.setdefault("triage", "expected")
        out.append(x)
    return out


def build():
    apps_yml = load("DATA/apps.yml")["apps"]
    matrix = load("matrix/masvs_matrix.yml")["controls"]
    app_order = [a["id"] for a in apps_yml]
    findings_files = {f.parent.name: load(f.relative_to(ROOT)) for f in sorted(ROOT.glob("apps/*/findings.yml"))}

    story = []
    story.append(p("Android MASVS Assessment Report", H1))
    story.append(p("Intentionally vulnerable training apps, mapped to OWASP MASVS v2.1.0 / MASTG v2.0.0", BODY))
    story.append(Spacer(1, 0.5 * cm))
    story.append(p("Honesty statement", H2))
    for line in [
        "These are public training apps with documented walkthroughs. Results are reproduced / "
        "found-by-method, never discoveries or 0-days.",
        "An AI assistant drafts the analysis, scripts and this report. It has very likely seen these "
        "apps' public write-ups during training, so expected classes come only from each app's own "
        "upstream documentation; found/missed measures method coverage on a known-vulnerable app.",
        "UnCrackable L1-L3 are reverse-engineering challenges, not vulnerable apps: no CVSS, outcome is "
        "'challenge solved by method X'. CVSS v4.0 applies only to InsecureBankv2 and DIVA, scored in "
        "the context of a deliberately vulnerable training app.",
        "All analysis to date is static only; every dynamic_confirmation field reads "
        "'pending (phase 8, dynamic)' until run on a device and recorded in the runbook.",
    ]:
        story.append(p("• " + line, BODY))
    story.append(PageBreak())

    story.append(p("MASVS v2.1.0 coverage matrix", H1))
    rows = [["Control", "Status", "Apps / reason"]]
    for cid in sorted(matrix):
        e = matrix[cid]
        detail = e.get("reason") or ", ".join(e.get("apps") or [])
        rows.append([cid, e["status"], detail])
    t = Table(rows, colWidths=[4 * cm, 2.5 * cm, 9.5 * cm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#333333")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t)
    story.append(PageBreak())

    for app_id in app_order:
        d = findings_files.get(app_id)
        if not d:
            continue
        story.append(p(app_id, H1))
        a = d.get("analysis", {})
        story.append(p(f"Analysis type: {a.get('type', 'static')} | Date: {a.get('date', '')}", SMALL))
        if a.get("mobsf"):
            story.append(p(f"MobSF: {a['mobsf']}", SMALL))
        for lim in a.get("limits") or []:
            story.append(p("Limit: " + lim, SMALL))
        if d.get("outcome"):
            story.append(p("Outcome: " + str(d["outcome"]), BODY))

        story.append(p("Pre-registration results", H3))
        pr_rows = [["Expected class", "Result", "Ref"]]
        for r in d.get("prereg_results") or []:
            pr_rows.append([p(r.get("expected_class", ""), SMALL), p(r.get("result", ""), SMALL),
                             p((r.get("ref") or "")[:120], SMALL)])
        pt = Table(pr_rows, colWidths=[6 * cm, 2.5 * cm, 7.5 * cm], repeatRows=1)
        pt.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                                 ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                                 ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(pt)

        fs = findings_of(d)
        if fs:
            story.append(p("Findings", H3))
            f_rows = [["ID", "Title", "MASVS", "Severity/CVSS", "Triage"]]
            for x in fs:
                sev = x.get("severity") or x.get("cvss_score") or ""
                score = f"{x.get('cvss_score')} {x.get('severity', '')}".strip() if x.get("cvss_score") else (x.get("severity") or "n/a")
                f_rows.append([p(x.get("id", "")), p(x.get("title", ""), SMALL), p(x.get("masvs", ""), SMALL),
                                p(score, SMALL), p(x.get("triage", ""), SMALL)])
            ft = Table(f_rows, colWidths=[1.8 * cm, 6.5 * cm, 3.2 * cm, 2.5 * cm, 2 * cm], repeatRows=1)
            ft.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                                     ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                                     ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story.append(ft)

        extras = d.get("extras") or []
        if extras:
            story.append(p(f"Extras (hand-triaged, {len(extras)}): "
                            + ", ".join(f"{x.get('id', '?')} ({x.get('triage', '?')})" for x in extras), SMALL))
        story.append(PageBreak())

    out = ROOT / "report" / "report.pdf"
    out.parent.mkdir(exist_ok=True)
    SimpleDocTemplate(str(out), pagesize=A4, topMargin=1.5 * cm, bottomMargin=1.5 * cm).build(story)
    return out


def main():
    out = build()
    size = out.stat().st_size
    print(f"wrote {out} ({size} bytes)")
    if size < 1000:
        print("ERROR: PDF suspiciously small")
        sys.exit(1)


if __name__ == "__main__":
    main()
