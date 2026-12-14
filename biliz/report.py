from datetime import datetime, timezone
from .analysis import analyze_claim

def build_markdown_report(claim, sources):
    result = analyze_claim(claim, sources)
    lines = [
        "# BİLİZ — Intelligence Review",
        "",
        f"**Generated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "## Claim under review",
        claim,
        "",
        "## Scope",
        f"Sources included: {len(sources)}",
        "",
        "## Source register",
    ]
    if not sources:
        lines.append("No sources are linked to this claim.")
    for s in sources:
        lines += [
            f"### {s['title']}",
            f"- Publisher: {s.get('publisher') or 'Not provided'}",
            f"- Published: {s.get('published_at') or 'Not provided'}",
            f"- URL: {s.get('url') or 'Not provided'}",
            f"- Type: {s.get('source_type') or 'Not provided'}",
            f"- Metadata indicator: {result['source_assessments'][[x['id'] for x in result['source_assessments']].index(s['id'])]['score']}/5",
            ""
        ]
    lines += ["## Textual review", ""]
    if result["textual_review"]:
        for item in result["textual_review"]:
            lines.append(f"- **{item['title']}** — similarity indicator {item['similarity']}; {item['reason']}")
    else:
        lines.append("No related text was detected by the basic matching heuristic.")
    lines += ["", "## Important limitations", result["notice"], "",
              "## Analyst notes", "Add human-reviewed findings, caveats, and follow-up questions here.", ""]
    return "\n".join(lines)
