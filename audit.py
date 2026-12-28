"""Step 8. Check the finished files the way a sceptical reader would. Reports only what it reads back from disk.

Run: .venv/bin/python audit.py
"""
import collections, json, re, sys, time, warnings
import openpyxl
from collect import ROOT
from workbook import CARD, GRID, RUBRIC, SEARCH

XLSX, DECK = ROOT / "outputs/dsp_credit_benchmark.xlsx", ROOT / "outputs/DSP_DISCOVERY_STRATEGY_DECK.md"
WRITTEN = (DECK, ROOT / "outputs/CREDIT_VISIBILITY_BRIEF.html", ROOT / "outputs/INTERVIEW_OUTLINE.md", ROOT / "outputs/CREDIT_VISIBILITY_SLIDES.pptx", ROOT / "outputs/PROJECT_PANEL.html")
ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!")
FIX = {"build": ".venv/bin/python workbook.py && .venv/bin/python deck.py && .venv/bin/python brief.py", "sample": "restore data/sample.csv, then .venv/bin/python score.py && .venv/bin/python workbook.py && .venv/bin/python deck.py && .venv/bin/python brief.py"}
results = []
FIX = {k: v + " && .venv/bin/python slides.py && .venv/bin/python panel.py" for k, v in FIX.items()}


def check(name, ok, seen, fix="build"):
    results.append(ok)
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {seen}" + ("" if ok else f"\n        Fix: {FIX[fix]}"))


def words(path):
    """Everything a reader sees, without the styling."""
    if path.suffix != ".pptx":
        return re.sub(r"<style>.*?</style>|<[^>]+>", "", path.read_text(), flags=re.S)
    from pptx import Presentation
    out = []
    for s in Presentation(path).slides:
        for x in s.shapes:
            out += [x.text_frame.text] if x.has_text_frame else [c.text for r in x.table.rows for c in r.cells] if x.has_table else [f"{v:.0%}" for p in x.chart.series for v in p.values]
        out.append(s.notes_slide.notes_text_frame.text)
    return "\n".join(out)


def recalculate():
    """Work every formula out again with a separate engine, so the saved values aren't trusted blindly."""
    import formulas
    warnings.filterwarnings("ignore")
    solved = formulas.ExcelModel().loads(str(XLSX)).finish().calculate()
    out = {}
    for name, cell in solved.items():
        m = re.fullmatch(r"'\[[^\]]+\](.+)'!([A-Z]+\d+)", str(name))
        if m and hasattr(cell, "value"):
            out[m[1].upper().replace("''", "'"), m[2]] = cell.value[0, 0]
    return out


def rows_all(sheet):
    return [r for r in sheet.iter_rows(min_row=6, values_only=True) if r[0]]


def main():
    print("1. Files")
    for p in (XLSX, *WRITTEN):
        ok = p.exists()
        check(p.name, ok, f"{p.stat().st_size:,} bytes, changed {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(p.stat().st_mtime))}" if ok else "not there")
    if not all(p.exists() for p in (XLSX, *WRITTEN)):
        sys.exit(1)

    print("2. Workbook")
    live, saved = openpyxl.load_workbook(XLSX), openpyxl.load_workbook(XLSX, data_only=True)
    check("Three required tabs", {CARD, GRID, RUBRIC} <= set(live.sheetnames), ", ".join(live.sheetnames))
    rows = [r for r in saved[GRID].iter_rows(min_row=6, max_col=5, values_only=True) if r[0]]
    per = collections.Counter(r[1] for r in rows)
    check("50 tracks, 10 per genre, no repeats", len(rows) == 50 == len({r[0] for r in rows}) and set(per.values()) == {10} and len(per) == 5, dict(per), "sample")
    formula = [(ws.title, c.coordinate) for ws in live for r in ws.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith("=")]
    bad = [(ws.title, c.coordinate, c.value) for ws in saved for r in ws.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith(ERRORS)]
    empty = [(s, c) for s, c in formula if saved[s][c].value is None]
    check("No formula errors saved in the file", not bad and not empty, f"{len(formula)} formulas, {len(bad)} errors, {len(empty)} without a value")
    again, wrong = recalculate(), []
    for s, c in formula:
        a, b = saved[s][c].value, again.get((s.upper(), c))
        same = b is not None and (abs(float(a) - float(b)) < 1e-9 if isinstance(a, (int, float)) and not isinstance(b, str) else str(a) == str(b))
        if not same:
            wrong.append((s, c, a, str(b)))
    check("Independent recalculation gives the same values", not wrong, f"{len(formula) - len(wrong)} of {len(formula)} match" + (f", first differences {wrong[:3]}" if wrong else ""))

    print("3. Honesty labels")
    for name in (CARD, RUBRIC):
        ws, tables, gaps = saved[name], 0, []
        for r in range(1, ws.max_row + 1):
            heads = {str(c.value): c.column for c in ws[r] if c.value}
            if {"sample_size", "source", "type"} <= set(heads):
                tables += 1
                k = r + 1
                while ws.cell(k, 1).value and ws.cell(k, heads["type"]).value:
                    gaps += [f"{h} row {k}" for h in ("sample_size", "source", "type") if ws.cell(k, heads[h]).value in (None, "")]
                    k += 1
        want = 5 if name == CARD else 1
        check(f"{name}: every summary table has sample_size, source and type", tables == want and not gaps, f"{tables} tables, {len(gaps)} gaps")
    kinds = collections.Counter(c.value for r in saved[CARD].iter_rows() for c in r if c.value in ("Observed", "Simulated", "Judged"))
    sim = [r for r in saved[CARD].iter_rows(values_only=True) if r[0] and "Simulated" in r]
    check("Search results are labelled Simulated", len(sim) == 6 and "SIMULATED" in str(saved[SEARCH]["A2"].value), dict(kinds))
    check("Rubric is labelled Judged, not measured", "JUDGED, NOT MEASURED" in str(saved[RUBRIC]["A2"].value), "label in A2")

    print("4. Written reports against workbook")
    everything = json.loads((ROOT / "data/deck_claims.json").read_text())
    have = {str(r[0]) for r in saved["Sources & Method"].iter_rows(min_row=8, values_only=True) if r[0]}
    for path in WRITTEN:
        text, claims, off = words(path), everything[path.name], []
        for c in claims["cells"]:
            v = saved[c["sheet"]][c["cell"]].value
            shown = f"{v:.0%}" if c["as"] == "pct" else f"{v:.0f}"
            if shown != c["shown"]:
                off.append((c, shown))
        check(f"{path.name}: every number equals its workbook cell", not off, f"{len(claims['cells'])} numbers traced" + (f", first {off[:2]}" if off else ""))
        known = {c["shown"] for c in claims["cells"] if c["as"] == "pct"} | set(claims["external"]) | ({r[4] for r in rows_all(saved[GRID])} if path.suffix == ".html" else set())  # one track is called "10%"
        found = re.findall(r"\d+(?:\.\d+)?%", text)
        loose = [p for p in found if p not in known]
        check(f"{path.name}: no percentage without a cell or a cited source", not loose, f"{len(found)} percentages, {len(loose)} unexplained {loose[:5]}")
        cited = set(re.findall(r"\[(S\d+)\]", text))
        check(f"{path.name}: sources listed, nothing left unfilled", cited <= have and "{{" not in text, f"{len(cited)} cited, {len(have)} listed")
    head = [c.value for c in saved[GRID][5]]
    sheet = {(r[0], head[c]): r[c] for r in rows_all(saved[GRID]) for c in range(6, 14)}
    panel = re.findall(r'data-id="([^"]+)" data-field="([^"]+)" data-status="([^"]+)"', WRITTEN[-1].read_text())
    wrong = [p for p in panel if sheet.get(p[:2]) != p[2]]
    check("PROJECT_PANEL.html: every track credit equals the workbook", len(panel) == 150 and not wrong, f"{len(panel)} credits compared, {len(wrong)} differ")
    print(f"\n{sum(results)} of {len(results)} checks passed.")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
