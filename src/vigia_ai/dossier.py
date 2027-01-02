"""E3 — Local web UI + dossier / draft-representation generator (Paper 5.11).

Turns one or more detector JSON reports (the reproducible output of
``vigia_ai.cli.run``) into:

* a **technical dossier** in Markdown — summary per report, every flagged
  finding in full, and a reproducibility annex carrying each input's
  SHA-256, the code version and the parameters used; and
* a **draft representation** (minuta de representação) in Markdown — a
  *draft only*: addressee, author and signature are blank fields for the
  citizen to fill in, review and sign themselves. Nothing is sent anywhere
  by this module; generating a draft is not filing anything.

Both renderers are deterministic: the same reports in the same order
produce byte-identical documents (no timestamps, no randomness), in
Portuguese, English or Spanish.

The **local web UI** is a single self-contained HTML page (inline CSS/JS,
no external resources, no network calls) that performs the same summary
and dossier generation entirely in the citizen's browser over report
files they pick locally. ``serve_ui`` serves that page on 127.0.0.1 only.

Honesty rule, as everywhere in this project: a flagged finding is a
**qualified indication, never proof** of any irregularity. Both documents
state this on their first lines, and the dossier lists flagged findings
only — unflagged findings stay in the source reports, which the annex
identifies by hash.
"""

from __future__ import annotations

import json

#: Finding levels that count as flagged for detectors that report a level
#: but no explicit ``flagged`` boolean (sobrepreco / regional use regional
#: fields; opacity uses its own band names).
_FLAGGED_LEVELS = {"alert", "critical", "incompatible", "opaque"}


def is_flagged(detector, finding):
    """Deterministic flagged test over any detector's finding dict.

    Order: an explicit ``flagged``/``flag``/``disguised_remuneration``
    boolean wins; then a flagged level; then a positive ``excess`` (teto /
    fracionamento only emit findings when the limit is breached, but the
    test stays explicit); semantic ``review`` candidates are *not* flagged
    (they are requests for human review, not indications).
    """
    if "flagged" in finding:
        return bool(finding["flagged"])
    if "disguised_remuneration" in finding:
        return bool(finding["disguised_remuneration"])
    if "flag" in finding:
        return bool(finding["flag"])
    level = finding.get("regional_level", finding.get("level"))
    if level in _FLAGGED_LEVELS:
        return True
    if "excess" in finding:
        return float(finding["excess"]) > 0
    return False


def load_report(path):
    """Load and minimally validate one detector JSON report."""
    with open(path, encoding="utf-8") as fh:
        report = json.load(fh)
    if not isinstance(report, dict) or "detector" not in report \
            or "findings" not in report:
        raise ValueError(f"not a vigia-ai detector report: {path}")
    return report


def summarise(reports):
    """Per-report summary rows + totals, in input order (deterministic)."""
    rows = []
    for report in reports:
        findings = report.get("findings", [])
        flagged = [f for f in findings
                   if is_flagged(report.get("detector", ""), f)]
        rows.append({
            "detector": report.get("detector", ""),
            "version": report.get("version", ""),
            "input_file": report.get("input_file", ""),
            "input_sha256": report.get("input_sha256", ""),
            "input_rows": report.get("input_rows", 0),
            "findings": len(findings),
            "flagged": len(flagged),
            "flagged_findings": flagged,
        })
    return rows


_STRINGS = {
    "pt": dict(
        dossier_title="Dossiê técnico VIGIA-AI",
        disclaimer=("Um achado sinalizado é um **indício qualificado, nunca "
                    "prova** de irregularidade. Este dossiê organiza saídas "
                    "determinísticas dos detectores para revisão humana; "
                    "nenhuma conclusão sobre pessoas ou órgãos é afirmada."),
        summary="Resumo dos relatórios",
        col_detector="Detector", col_input="Arquivo de entrada",
        col_rows="Linhas", col_findings="Achados", col_flagged="Sinalizados",
        flagged_section="Achados sinalizados (texto integral)",
        none_flagged="Nenhum achado sinalizado neste conjunto de relatórios.",
        annex="Anexo de reprodutibilidade",
        annex_text=("Cada relatório-fonte é identificado pelo SHA-256 do seu "
                    "arquivo de entrada, pela versão do código e pelos "
                    "parâmetros utilizados, para que qualquer pessoa possa "
                    "reexecutar os detectores e conferir este dossiê."),
        parameters="Parâmetros",
        rep_title="MINUTA de representação — rascunho para revisão e assinatura do cidadão",
        rep_draft_note=("**RASCUNHO.** Este documento é uma minuta gerada "
                        "automaticamente a partir de relatórios de detectores. "
                        "Ele **não foi enviado a nenhum órgão**, não está "
                        "assinado e só produz efeitos se o cidadão o revisar, "
                        "completar os campos em branco, assinar e protocolar "
                        "por conta própria."),
        rep_to="Ao(À): ________________________________________ (órgão de controle destinatário)",
        rep_from="Representante: ________________________________________ (nome completo, documento e endereço — preencher)",
        rep_facts="Dos fatos apontados pelos detectores",
        rep_facts_intro=("Os relatórios técnicos anexos, gerados pelos "
                         "detectores determinísticos do VIGIA-AI, sinalizaram "
                         "os seguintes indícios, que se submetem à apuração "
                         "do órgão de controle:"),
        rep_none=("Os relatórios anexos não sinalizaram achados neste "
                  "conjunto; uma representação sem indícios concretos não é "
                  "recomendada."),
        rep_requests="Dos pedidos",
        rep_request_items=[
            "a apuração dos fatos acima pelo órgão de controle competente;",
            "a adoção das medidas corretivas e sancionatórias cabíveis, se confirmados os indícios após o contraditório;",
            "ciência ao representante das providências adotadas.",
        ],
        rep_legal=("Fundamento: Constituição Federal, art. 5º, XXXIV, \"a\" "
                   "(direito de petição) e art. 74, § 2º (qualquer cidadão é "
                   "parte legítima para denunciar irregularidades ou "
                   "ilegalidades perante o Tribunal de Contas da União), e "
                   "Lei nº 12.527/2011 (Lei de Acesso à Informação)."),
        rep_signature="Local e data: ______________________    Assinatura: ______________________",
        entity_line="Ente/órgão examinado: {entity}",
    ),
    "en": dict(
        dossier_title="VIGIA-AI technical dossier",
        disclaimer=("A flagged finding is a **qualified indication, never "
                    "proof** of any irregularity. This dossier organises "
                    "deterministic detector outputs for human review; no "
                    "conclusion about any person or body is asserted."),
        summary="Report summary",
        col_detector="Detector", col_input="Input file",
        col_rows="Rows", col_findings="Findings", col_flagged="Flagged",
        flagged_section="Flagged findings (full text)",
        none_flagged="No flagged findings in this set of reports.",
        annex="Reproducibility annex",
        annex_text=("Each source report is identified by the SHA-256 of its "
                    "input file, the code version and the parameters used, "
                    "so anyone can re-run the detectors and check this "
                    "dossier."),
        parameters="Parameters",
        rep_title="DRAFT representation — draft for the citizen to review and sign",
        rep_draft_note=("**DRAFT.** This document is a draft generated "
                        "automatically from detector reports. It **has not "
                        "been sent to any body**, it is unsigned, and it "
                        "only takes effect if the citizen reviews it, fills "
                        "in the blank fields, signs it and files it "
                        "themselves."),
        rep_to="To: ________________________________________ (oversight body addressee)",
        rep_from="Representative: ________________________________________ (full name, ID and address — fill in)",
        rep_facts="Facts indicated by the detectors",
        rep_facts_intro=("The attached technical reports, generated by the "
                         "deterministic VIGIA-AI detectors, flagged the "
                         "following indications, submitted to the oversight "
                         "body for investigation:"),
        rep_none=("The attached reports flagged no findings in this set; a "
                  "representation without concrete indications is not "
                  "recommended."),
        rep_requests="Requests",
        rep_request_items=[
            "investigation of the facts above by the competent oversight body;",
            "the corrective and sanctioning measures that apply, if the indications are confirmed after due process;",
            "notice to the representative of the measures taken.",
        ],
        rep_legal=("Basis: Federal Constitution, art. 5, XXXIV, \"a\" (right "
                   "of petition) and art. 74, para. 2 (any citizen has "
                   "standing to report irregularities or illegalities to "
                   "the Federal Court of Accounts), and Law 12,527/2011 "
                   "(Access to Information Law)."),
        rep_signature="Place and date: ______________________    Signature: ______________________",
        entity_line="Body examined: {entity}",
    ),
    "es": dict(
        dossier_title="Expediente técnico VIGIA-AI",
        disclaimer=("Un hallazgo señalado es un **indicio calificado, nunca "
                    "una prueba** de irregularidad. Este expediente organiza "
                    "salidas determinísticas de los detectores para revisión "
                    "humana; no se afirma ninguna conclusión sobre personas "
                    "u órganos."),
        summary="Resumen de los informes",
        col_detector="Detector", col_input="Archivo de entrada",
        col_rows="Filas", col_findings="Hallazgos", col_flagged="Señalados",
        flagged_section="Hallazgos señalados (texto íntegro)",
        none_flagged="Ningún hallazgo señalado en este conjunto de informes.",
        annex="Anexo de reproducibilidad",
        annex_text=("Cada informe fuente se identifica por el SHA-256 de su "
                    "archivo de entrada, la versión del código y los "
                    "parámetros utilizados, para que cualquiera pueda volver "
                    "a ejecutar los detectores y verificar este expediente."),
        parameters="Parámetros",
        rep_title="BORRADOR de representación — borrador para revisión y firma del ciudadano",
        rep_draft_note=("**BORRADOR.** Este documento es un borrador generado "
                        "automáticamente a partir de informes de detectores. "
                        "**No fue enviado a ningún órgano**, no está firmado "
                        "y solo produce efectos si el ciudadano lo revisa, "
                        "completa los campos en blanco, lo firma y lo "
                        "presenta por su propia cuenta."),
        rep_to="A: ________________________________________ (órgano de control destinatario)",
        rep_from="Representante: ________________________________________ (nombre completo, documento y dirección — completar)",
        rep_facts="De los hechos señalados por los detectores",
        rep_facts_intro=("Los informes técnicos adjuntos, generados por los "
                         "detectores determinísticos de VIGIA-AI, señalaron "
                         "los siguientes indicios, que se someten a la "
                         "investigación del órgano de control:"),
        rep_none=("Los informes adjuntos no señalaron hallazgos en este "
                  "conjunto; no se recomienda una representación sin "
                  "indicios concretos."),
        rep_requests="De las solicitudes",
        rep_request_items=[
            "la investigación de los hechos anteriores por el órgano de control competente;",
            "la adopción de las medidas correctivas y sancionatorias que correspondan, si los indicios se confirman tras el debido proceso;",
            "notificación al representante de las medidas adoptadas.",
        ],
        rep_legal=("Fundamento: Constitución Federal, art. 5, XXXIV, \"a\" "
                   "(derecho de petición) y art. 74, § 2º (todo ciudadano "
                   "tiene legitimación para denunciar irregularidades o "
                   "ilegalidades ante el Tribunal de Cuentas de la Unión), y "
                   "Ley nº 12.527/2011 (Ley de Acceso a la Información)."),
        rep_signature="Lugar y fecha: ______________________    Firma: ______________________",
        entity_line="Ente/órgano examinado: {entity}",
    ),
}


def _strings(lang):
    if lang not in _STRINGS:
        raise ValueError(f"unsupported language: {lang}")
    return _STRINGS[lang]


def _finding_line(detector, finding):
    return "- `{}`: `{}`".format(
        detector, json.dumps(finding, ensure_ascii=False, sort_keys=True))


def render_dossier(reports, lang="pt", entity=""):
    """Markdown technical dossier over detector reports (deterministic)."""
    s = _strings(lang)
    rows = summarise(reports)
    out = [f"# {s['dossier_title']}", "", s["disclaimer"], ""]
    if entity:
        out += [s["entity_line"].format(entity=entity), ""]
    out += [f"## {s['summary']}", "",
            f"| {s['col_detector']} | {s['col_input']} | {s['col_rows']} "
            f"| {s['col_findings']} | {s['col_flagged']} |",
            "|---|---|---:|---:|---:|"]
    for r in rows:
        out.append(f"| {r['detector']} | {r['input_file']} | {r['input_rows']} "
                   f"| {r['findings']} | {r['flagged']} |")
    out += ["", f"## {s['flagged_section']}", ""]
    any_flagged = False
    for r in rows:
        for f in r["flagged_findings"]:
            any_flagged = True
            out.append(_finding_line(r["detector"], f))
    if not any_flagged:
        out.append(s["none_flagged"])
    out += ["", f"## {s['annex']}", "", s["annex_text"], ""]
    for report, r in zip(reports, rows):
        out.append(f"- `{r['detector']}` — SHA-256: `{r['input_sha256']}` "
                   f"— version: `{r['version']}`")
        out.append(f"  {s['parameters']}: `"
                   + json.dumps(report.get("parameters", {}),
                                ensure_ascii=False, sort_keys=True) + "`")
    out.append("")
    return "\n".join(out)


def render_representation(reports, lang="pt", entity=""):
    """Markdown DRAFT representation over the flagged findings only."""
    s = _strings(lang)
    rows = summarise(reports)
    out = [f"# {s['rep_title']}", "", s["rep_draft_note"], "",
           s["rep_to"], "", s["rep_from"], ""]
    if entity:
        out += [s["entity_line"].format(entity=entity), ""]
    out += [f"## {s['rep_facts']}", ""]
    flagged_lines = [_finding_line(r["detector"], f)
                     for r in rows for f in r["flagged_findings"]]
    if flagged_lines:
        out += [s["rep_facts_intro"], ""] + flagged_lines + [""]
    else:
        out += [s["rep_none"], ""]
    out += [s["rep_legal"], "", f"## {s['rep_requests']}", ""]
    out += [f"{i}. {item}" for i, item in
            enumerate(s["rep_request_items"], start=1)]
    out += ["", s["rep_signature"], ""]
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Local web UI — one self-contained page, no external resources, no network.
# ---------------------------------------------------------------------------

_UI_TEMPLATE = """<!DOCTYPE html>
<html lang="__LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VIGIA-AI — __UI_TITLE__</title>
<style>
body{font-family:system-ui,sans-serif;background:#fff;color:#111;margin:2rem auto;max-width:60rem;padding:0 1rem}
h1{font-size:1.4rem} .warn{border:1px solid #111;padding:.8rem}
table{border-collapse:collapse} td,th{border:1px solid #999;padding:.3rem .6rem}
pre{white-space:pre-wrap;border:1px solid #999;padding:.8rem}
button{padding:.5rem 1rem}
</style>
</head>
<body>
<h1>VIGIA-AI — __UI_TITLE__</h1>
<p class="warn">__UI_WARN__</p>
<p>__UI_PICK__ <input type="file" id="files" accept=".json" multiple></p>
<div id="summary"></div>
<p><button id="gen" disabled>__UI_GEN__</button></p>
<pre id="out"></pre>
<script>
"use strict";
var reports=[];
function isFlagged(f){
  if("flagged" in f) return !!f.flagged;
  if("disguised_remuneration" in f) return !!f.disguised_remuneration;
  if("flag" in f) return !!f.flag;
  var lv=f.regional_level||f.level;
  if(["alert","critical","incompatible","opaque"].indexOf(lv)>=0) return true;
  if("excess" in f) return Number(f.excess)>0;
  return false;
}
document.getElementById("files").addEventListener("change",function(ev){
  reports=[]; var files=Array.prototype.slice.call(ev.target.files);
  var done=0;
  files.forEach(function(file){
    var reader=new FileReader();
    reader.onload=function(){
      try{ reports.push(JSON.parse(reader.result)); }catch(e){}
      done++;
      if(done===files.length){
        var html="<table><tr><th>Detector</th><th>Findings</th><th>Flagged</th></tr>";
        reports.forEach(function(r){
          var fl=r.findings.filter(isFlagged).length;
          html+="<tr><td>"+r.detector+"</td><td>"+r.findings.length+"</td><td>"+fl+"</td></tr>";
        });
        document.getElementById("summary").innerHTML=html+"</table>";
        document.getElementById("gen").disabled=reports.length===0;
      }
    };
    reader.readAsText(file);
  });
});
document.getElementById("gen").addEventListener("click",function(){
  var lines=["# VIGIA-AI dossier",""];
  reports.forEach(function(r){
    lines.push("## "+r.detector+" — SHA-256: "+r.input_sha256);
    r.findings.filter(isFlagged).forEach(function(f){
      lines.push("- `"+r.detector+"`: `"+JSON.stringify(f)+"`");
    });
    lines.push("");
  });
  document.getElementById("out").textContent=lines.join("\\n");
});
</script>
</body>
</html>
"""

_UI_STRINGS = {
    "pt": ("Interface local", "Tudo roda no seu navegador: nenhum arquivo sai deste aparelho. Um achado sinalizado é um indício qualificado, nunca prova.",
           "Escolha um ou mais relatórios JSON dos detectores:", "Gerar dossiê"),
    "en": ("Local interface", "Everything runs in your browser: no file leaves this device. A flagged finding is a qualified indication, never proof.",
           "Pick one or more detector JSON reports:", "Generate dossier"),
    "es": ("Interfaz local", "Todo se ejecuta en su navegador: ningún archivo sale de este dispositivo. Un hallazgo señalado es un indicio calificado, nunca una prueba.",
           "Elija uno o más informes JSON de los detectores:", "Generar expediente"),
}


def render_ui_html(lang="pt"):
    """The standalone local UI page (offline, self-contained)."""
    if lang not in _UI_STRINGS:
        raise ValueError(f"unsupported language: {lang}")
    title, warn, pick, gen = _UI_STRINGS[lang]
    html_lang = {"pt": "pt-BR", "en": "en", "es": "es"}[lang]
    return (_UI_TEMPLATE.replace("__LANG__", html_lang)
            .replace("__UI_TITLE__", title).replace("__UI_WARN__", warn)
            .replace("__UI_PICK__", pick).replace("__UI_GEN__", gen))


def serve_ui(port=8765, lang="pt"):
    """Serve the local UI on 127.0.0.1 only (blocking; Ctrl-C to stop)."""
    from http.server import BaseHTTPRequestHandler, HTTPServer

    page = render_ui_html(lang).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"VIGIA-AI local UI: http://127.0.0.1:{port}/ (Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0
