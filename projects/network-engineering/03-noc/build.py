from watch import ROOT, analyse, csv, json

with (ROOT / 'link.csv').open() as f:
    rows = list(csv.reader(f))[1:]
reports = [analyse(rows[:i+1]) for i in range(len(rows))]
template = (ROOT / 'panel.html').read_text(encoding='utf8')
payload = json.dumps(reports).replace('<', r'\u003c')
(ROOT / 'dashboard.html').write_text(template.replace('REPORT_DATA', payload)
    .replace('value="10" max="10"', f'value="{len(rows)-1}" max="{len(rows)-1}"'), encoding='utf8')
