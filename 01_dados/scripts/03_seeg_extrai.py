"""Lê em fluxo a aba 'Dados' da planilha municipal resumida do SEEG 14.0 (872 MB de XML) e grava um CSV
longo com as dimensões e os anos 2020-2025 (tCO2e GWP-AR5)."""
import zipfile, re, csv, gzip, sys
from pathlib import Path
from xml.etree.ElementTree import iterparse
R = Path(__file__).resolve().parents[1]
X = R/'brutos/novos/Dados-municipais-resumido-CO2e-GWP-AR5-14.0.xlsx'
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
z = zipfile.ZipFile(X)
ss = []
for ev, el in iterparse(z.open('xl/sharedStrings.xml')):
    if el.tag == NS+'si':
        ss.append(''.join(t.text or '' for t in el.iter(NS+'t')).strip()); el.clear()
def col(ref):
    n = 0
    for ch in ref:
        if ch.isalpha(): n = n*26 + ord(ch) - 64
        else: break
    return n - 1
hdr = None; n = 0
with gzip.open(R/'brutos/novos/seeg14_municipios_dados_2020_2025.csv.gz', 'wt', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    for ev, el in iterparse(z.open('xl/worksheets/sheet3.xml')):
        if el.tag != NS+'row': continue
        vals = {}
        for c in el:
            v = c.find(NS+'v')
            if v is None or v.text is None: continue
            vals[col(c.get('r'))] = ss[int(v.text)] if c.get('t') == 's' else v.text
        el.clear()
        if hdr is None:
            hdr = [vals.get(i, '') for i in range(max(vals)+1)]
            keep = list(range(9)) + [i for i, h in enumerate(hdr) if h.isdigit() and int(h) >= 2020]
            w.writerow([hdr[i] for i in keep]); print(hdr, file=sys.stderr); continue
        w.writerow([vals.get(i, '') for i in keep]); n += 1
print('linhas', n)
