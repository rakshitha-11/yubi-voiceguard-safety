"""Report serialization and dependency-free HTML rendering."""
import html
import json
from pathlib import Path

def write_json(result, path: str, input_errors=None):
    payload = {
        "product": "VoiceGuard",
        "summary": result.summary(),
        "findings": [f.to_dict() for f in result.findings],
        "input_errors": input_errors or [],
    }
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")

def write_html(result, path: str, input_errors=None):
    summary = result.summary()
    rows = []
    for f in result.findings:
        rows.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                html.escape(f.severity), html.escape(f.rule_id), html.escape(f.session_id),
                html.escape(str(f.seq)), html.escape(f.message)
            )
        )
    errors = "".join(f"<li>{html.escape(e)}</li>" for e in (input_errors or []))
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><title>VoiceGuard Audit</title>
<style>body{{font:15px system-ui;margin:32px;color:#172033}} .grid{{display:flex;gap:16px;flex-wrap:wrap}}
.card{{padding:16px 22px;background:#f2f5f9;border-radius:10px}} table{{border-collapse:collapse;width:100%;margin-top:20px}}
td,th{{padding:10px;border-bottom:1px solid #ddd;text-align:left}} th{{background:#f2f5f9}}
</style></head><body><h1>VoiceGuard Safety Audit</h1><p>Deterministic transcript/event audit</p>
<div class="grid"><div class="card">Sessions<br><b>{summary['sessions']}</b></div>
<div class="card">Events<br><b>{summary['events']}</b></div><div class="card">Findings<br><b>{summary['finding_count']}</b></div>
<div class="card">Elapsed ms<br><b>{summary['elapsed_ms']}</b></div>
<div class="card">Events/sec<br><b>{summary['events_per_second']}</b></div></div>
<h2>Findings</h2><table><thead><tr><th>Severity</th><th>Rule</th><th>Session</th><th>Seq</th><th>Explanation</th></tr></thead>
<tbody>{''.join(rows) or '<tr><td colspan="5">No findings</td></tr>'}</tbody></table>
<h2>Input errors</h2><ul>{errors or '<li>None</li>'}</ul>
<p><small>Prototype only: rule-based findings require policy-owner review.</small></p></body></html>"""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(doc, encoding="utf-8")
