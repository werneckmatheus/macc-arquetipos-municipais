"""Frota SENATRAN por município e tipo -> frota_municipios.csv (casamento por nome+UF com os nomes do IBGE)."""
import unicodedata, re
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1]
ARQ = R/'brutos/novos/frota_por_municipio_e_tipo_outubro_2026.xlsx'; ANO_MES = '2026-10'
f = pd.read_excel(ARQ, header=None, engine='calamine')
hdr = f.index[f[0] == 'UF'][-1]
f.columns = [str(c).strip() for c in f.iloc[hdr]]; f = f.iloc[hdr+1:]
f = f[f.UF.astype(str).str.fullmatch(r'[A-Z]{2}') & f.MUNICIPIO.notna()].copy()
num = [c for c in f.columns if c not in ('UF', 'MUNICIPIO')]
f[num] = f[num].apply(pd.to_numeric, errors='coerce').fillna(0).astype('int64')

def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().upper()
    s = s.replace("'", ' ').replace('-', ' ').replace('`', ' ')
    return re.sub(r'\s+', ' ', re.sub(r'[^A-Z ]', ' ', s)).strip()

ibge = pd.read_csv(R/'processados/censo_pib_oficial.csv')[['codigo_ibge', 'municipio', 'uf']]
# Boa Esperança do Norte (MT, instalado em 2025) não existe no Censo 2022, mas consta da frota e da base do estudo
ibge = pd.concat([ibge, pd.DataFrame([{'codigo_ibge': 5101837, 'municipio': 'Boa Esperança do Norte', 'uf': 'MT'}])], ignore_index=True)
ibge['k'] = ibge.uf + '|' + ibge.municipio.map(norm)
f['k'] = f.UF + '|' + f.MUNICIPIO.map(norm)
# Grafias do RENAVAM que diferem do nome oficial do IBGE (conferidas uma a uma; ver relatório)
ALIAS = {}
import json
p = R/'scripts/frota_alias.json'
if p.exists(): ALIAS = json.load(open(p, encoding='utf-8'))
f['k'] = f.k.replace(ALIAS)
m = f.merge(ibge, on='k', how='left')
sem = m[m.codigo_ibge.isna()][['UF', 'MUNICIPIO', 'TOTAL']]
falt = ibge[~ibge.k.isin(f.k)]
print('linhas SENATRAN', len(f), '| casadas', m.codigo_ibge.notna().sum(), '| sem código', len(sem), '| IBGE sem frota', len(falt))
print(sem.to_string()); print(falt.to_string())
print('duplicados', m.codigo_ibge.dropna().duplicated().sum())
ok = m[m.codigo_ibge.notna()].copy()
out = pd.DataFrame({'codigo_ibge': ok.codigo_ibge.astype(int), 'ano_mes': ANO_MES,
    'automoveis': ok['AUTOMOVEL'], 'motocicletas': ok['MOTOCICLETA'], 'onibus': ok['ONIBUS'],
    'micro_onibus': ok['MICRO-ONIBUS'], 'caminhoes': ok['CAMINHAO'], 'total': ok['TOTAL'],
    # colunas extras (fora do contrato, ao final)
    'motonetas': ok['MOTONETA'], 'caminhoes_trator': ok['CAMINHAO TRATOR'], 'caminhonetes': ok['CAMINHONETE'],
    'camionetas': ok['CAMIONETA'], 'utilitarios': ok['UTILITARIO']}).sort_values('codigo_ibge')
out.to_csv(R/'processados/frota_municipios.csv', index=False, encoding='utf-8-sig')
print(out.drop(columns=['codigo_ibge', 'ano_mes']).sum()); print('total planilha (todas as linhas):', f.TOTAL.sum(), '| soma dos tipos = total?', (f[[c for c in num if c != 'TOTAL']].sum(axis=1) == f.TOTAL).all())
print(out[out.codigo_ibge == 3304557].T)
