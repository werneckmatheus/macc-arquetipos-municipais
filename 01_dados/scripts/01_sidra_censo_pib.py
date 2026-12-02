"""Monta censo_pib_oficial.csv a partir das tabelas SIDRA (API servicodados.ibge.gov.br v3)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]
J = json.load(open(R/'brutos/novos/sidra_censo2022_pib_municipios.json', encoding='utf-8'))

def tab(t):
    """Devolve DataFrame longo: codigo_ibge, nome, var, cat(s), periodo, valor."""
    rows = []
    for v in J['tabelas'][t]['dados']:
        for res in v['resultados']:
            cats = tuple(list(c['categoria'].keys())[0] for c in res['classificacoes'])
            for s in res['series']:
                for per, val in s['serie'].items():
                    rows.append((int(s['localidade']['id']), s['localidade']['nome'], int(v['id']), cats, per, val))
    d = pd.DataFrame(rows, columns=['codigo_ibge','nome','var','cats','periodo','valor_txt'])
    d['valor'] = pd.to_numeric(d.valor_txt, errors='coerce')   # '-' = zero; '...' / 'X' = não disponível
    d.loc[d.valor_txt == '-', 'valor'] = 0
    return d

def piv(d, col):
    return d.set_index(['codigo_ibge', col]).valor.unstack(col)

t = tab('4714'); p = piv(t, 'var')
out = pd.DataFrame({'populacao': p[93], 'area_km2': p[6318], 'densidade_hab_km2': p[614]})
nomes = t.drop_duplicates('codigo_ibge').set_index('codigo_ibge').nome
out.insert(0, 'municipio', nomes.str.replace(r' - [A-Z]{2}$', '', regex=True))
out.insert(1, 'uf', nomes.str.extract(r' - ([A-Z]{2})$')[0])
REG = {'1': 'Norte', '2': 'Nordeste', '3': 'Sudeste', '4': 'Sul', '5': 'Centro-Oeste'}
out.insert(2, 'regiao', [REG[str(c)[0]] for c in out.index])

t = tab('9923'); t['c'] = t.cats.str[0]; p = piv(t, 'c')
out['pct_pop_urbana'] = (100 * p['1'] / p['6795']).round(2)
t = tab('6805'); t['c'] = t.cats.str[0]; p = piv(t, 'c')
out['pct_esgoto_rede'] = (100 * p['46290'] / p['46292']).round(2)          # rede geral, pluvial ou fossa ligada à rede
t = tab('6803'); t['c'] = t.cats.str[0]; p = piv(t, 'c')
out['pct_agua_rede'] = (100 * p['72144'] / p['72129']).round(2)            # ver relatório: definição escolhida por aderência à base anterior
out['pct_agua_rede_com_ligacao'] = (100 * (p['72144'] + p['72145']) / p['72129']).round(2)
t = tab('6892'); t['c'] = t.cats.str[0]; p = piv(t, 'c')
out['pct_lixo_coletado'] = (100 * p['2520'] / p['10972']).round(2)
out['taxa_alfabetizacao'] = piv(tab('9543'), 'var')[2513]
t = tab('5938')
for ano in ('2021', '2023'):
    p = piv(t[t.periodo == ano], 'var')
    suf = '' if ano == '2021' else '_2023'
    out['pib_mil_reais' + suf] = p[37]
    if ano == '2021':   # VAB por atividade de 2023 ainda vem como '...' (não disponível) na API
        out['pct_vab_agro'] = (100 * p[513] / p[498]).round(4)
        out['pct_vab_industria'] = (100 * p[517] / p[498]).round(4)
out['pib_per_capita'] = (out.pib_mil_reais * 1000 / out.populacao).round(4)
out['log_pib_per_capita'] = np.log10(out.pib_per_capita).round(4)
out['log_densidade'] = np.log10(out.densidade_hab_km2).round(4)
out['esgoto_adequado'] = (out.pct_esgoto_rede >= 50).astype(int)
out = out.reset_index()
COLS = ['codigo_ibge','municipio','uf','regiao','populacao','area_km2','densidade_hab_km2','pct_pop_urbana','pct_esgoto_rede','pct_agua_rede','pct_lixo_coletado','taxa_alfabetizacao','pib_mil_reais','pib_per_capita','pct_vab_agro','log_pib_per_capita','log_densidade','esgoto_adequado']
out[COLS].to_csv(R/'processados/censo_pib_oficial.csv', index=False, encoding='utf-8-sig')
out[['codigo_ibge','pct_agua_rede_com_ligacao','pct_vab_industria','pib_mil_reais_2023']].to_csv(R/'processados/censo_pib_oficial_extras.csv', index=False, encoding='utf-8-sig')
print(out.shape); print(out.isna().sum()[out.isna().sum() > 0]); print(out[out.codigo_ibge == 3304557].T)
