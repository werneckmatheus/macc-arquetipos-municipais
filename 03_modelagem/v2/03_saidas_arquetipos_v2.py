"""v2 - nomes, perfis, transição v1 -> v2, figuras e mapa dos arquétipos (k em k_escolhido_v2.json)."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

V2 = Path(__file__).resolve().parent
R = V2.parents[1]; S = V2 / 'saidas'; F = V2 / 'figuras'
d = pd.read_pickle(S / '_tmp_arquetipos_v2.pkl'); meta = json.load(open(S / '_tmp_meta_v2.json', encoding='utf-8'))
val = pd.read_csv(S / 'validacao_k_v2.csv', encoding='utf-8-sig'); var = pd.read_csv(S / 'pca_variancia_v2.csv', encoding='utf-8-sig')
K = meta['k']
# Nomes atribuídos após inspeção dos perfis medianos (rodada k = 8, random_state = 42). Cada arquétipo é ancorado num
# município típico, para o nome não depender do número interno do cluster.
ANCORAS = [('A1', 'Rio de Janeiro', 'RJ', 'Grandes centros urbanos e metrópoles'),
           ('A2', 'Rio Verde', 'GO', 'Polos industriais e do agronegócio, de renda alta e muito motorizados'),
           ('A3', 'Alegrete', 'RS', 'Pequenas cidades do Sudeste e Sul com saneamento em rede'),
           ('A4', 'Canguçu', 'RS', 'Municípios rurais do Sul, agropecuários e motorizados, sem rede de esgoto'),
           ('A5', 'Caxias', 'MA', 'Pequenas cidades de baixa renda em urbanização, saneamento parcial'),
           ('A6', 'Breves', 'PA', 'Municípios rurais de baixa renda e saneamento precário'),
           ('A7', 'Altamira', 'PA', 'Fronteira agropecuária de baixa densidade e alta emissão de uso da terra'),
           ('A8', 'Cubatão', 'SP', 'Enclaves de energia e indústria pesada, de alta emissão per capita')]
assert K == len(ANCORAS), 'os nomes foram atribuídos para k = 8; reveja ANCORAS se mudar k'
mapa = {}
for a, nome, uf, rot in ANCORAS:
    c = int(d[(d.nome == nome) & (d.uf == uf)].cluster_kmeans.iloc[0])
    assert c not in mapa, f'âncoras {a} e {mapa.get(c)} caíram no mesmo cluster'
    mapa[c] = (a, rot)
d['arquetipo'] = d.cluster_kmeans.map(lambda c: mapa[c][0]); d['nome_arquetipo'] = d.cluster_kmeans.map(lambda c: mapa[c][1])
ordem = [a for a, *_ in ANCORAS]
v1 = pd.read_csv(R / '03_modelagem/saidas/arquetipos_municipios_preliminar.csv', encoding='utf-8-sig')[['codigo_ibge', 'arquetipo']].rename(columns={'arquetipo': 'arquetipo_v1'})
d = d.merge(v1, on='codigo_ibge', how='left'); d['arquetipo_v1'] = d.arquetipo_v1.fillna('sem v1')

med = ['populacao', 'densidade_hab_km2', 'pct_pop_urbana', 'pib_per_capita', 'pct_vab_agro', 'pct_vab_industria', 'pct_esgoto_rede', 'pct_esgoto_precario',
       'pct_agua_rede', 'pct_lixo_coletado', 'emis_pc_transportes', 'emis_pc_energia_exc_transportes', 'emis_pc_residuos_tratado', 'emis_pc_agro', 'emis_pc_mut',
       'auto_por_mil_hab', 'moto_por_mil_hab', 'onibus_por_mil_hab', 'caminhao_por_mil_hab', 'regic_classe']
prof = d.groupby(['arquetipo', 'nome_arquetipo']).agg(n_municipios=('codigo_ibge', 'size'), populacao_total=('populacao', 'sum'), n_capitais=('capital', 'sum')).reset_index()
prof = prof.merge(d.groupby('arquetipo')[med].median().add_prefix('mediana_').reset_index(), on='arquetipo')
prof['pct_regic_metropole_ou_capital_regional'] = prof.arquetipo.map(lambda a: 100 * (d[d.arquetipo == a].regic_classe >= 4).mean())
prof['exemplos_maiores'] = prof.arquetipo.map(lambda a: ', '.join(d[d.arquetipo == a].sort_values('populacao', ascending=False).nome.head(6)))
prof['regioes_pct_municipios'] = prof.arquetipo.map(lambda a: '; '.join(f'{k} {v:.0f}%' for k, v in (d[d.arquetipo == a].regiao.value_counts(normalize=True) * 100).items() if v >= 5))
prof['v1_predominante'] = prof.arquetipo.map(lambda a: d[(d.arquetipo == a) & (d.arquetipo_v1 != 'sem v1')].arquetipo_v1.value_counts().idxmax())
prof['status'] = 'provisório (nomes por inspeção dos perfis)'
prof.to_csv(S / 'perfil_arquetipos_v2.csv', index=False, encoding='utf-8-sig')

tr = pd.crosstab(d.arquetipo_v1, d.arquetipo, margins=True, margins_name='Total')
trp = pd.crosstab(d.arquetipo_v1, d.arquetipo, values=d.populacao / 1e6, aggfunc='sum', margins=True, margins_name='Total').fillna(0).round(2)
tr.to_csv(S / 'transicao_v1_v2_municipios.csv', encoding='utf-8-sig'); trp.to_csv(S / 'transicao_v1_v2_populacao_mi.csv', encoding='utf-8-sig')

cols = ['codigo_ibge', 'nome', 'uf', 'regiao', 'capital', 'arquetipo', 'nome_arquetipo', 'arquetipo_v1', 'populacao', 'densidade_hab_km2', 'pib_per_capita'] + meta['variaveis'] \
       + ['nivel_hierarquia', 'em_arranjo_populacional', 'seeg_disposicao_confiavel', 'cluster_ward', 'cluster_gmm', 'CP1', 'CP2', 'latitude', 'longitude']
cols = list(dict.fromkeys(cols))
d[cols].sort_values(['uf', 'nome']).to_csv(V2 / 'arquetipos_v2.csv', index=False, encoding='utf-8-sig')

# heterogeneidade interna do maior arquétipo (A1): tamanho x REGIC
a1 = d[d.arquetipo == 'A1'].copy()
a1['porte'] = pd.cut(a1.populacao, [0, 5e4, 1e5, 5e5, 1e6, 1e8], labels=['até 50 mil', '50-100 mil', '100-500 mil', '500 mil-1 mi', 'mais de 1 mi'])
het = a1.groupby('porte', observed=True).agg(n=('codigo_ibge', 'size'), pop_mi=('populacao', lambda s: s.sum() / 1e6),
                                             em_arranjo=('em_arranjo_populacional', 'sum'), regic_metropole=('regic_classe', lambda s: int((s == 5).sum()))).reset_index()
het.to_csv(S / 'A1_v2_por_porte.csv', index=False, encoding='utf-8-sig')

cores = dict(zip(ordem, ['#1B365D', '#8E44AD', '#2E86C1', '#E67E22', '#16A085', '#C0392B', '#B7950B', '#555555']))
fig, ax = plt.subplots(1, 4, figsize=(16, 3.6))
for a, (c, t) in zip(ax, [('silhueta', 'Silhueta (maior = melhor)'), ('calinski_harabasz', 'Calinski-Harabasz (maior = melhor)'), ('davies_bouldin', 'Davies-Bouldin (menor = melhor)'), ('ari_bootstrap_medio', f"Estabilidade: ARI médio em {int(val.n_bootstrap.iloc[0])} bootstraps")]):
    a.plot(val.k, val[c], marker='o', color='#1B365D'); a.axvline(K, ls='--', color='#C0392B', lw=1); a.set_title(t, fontsize=10); a.set_xlabel('número de grupos (k)'); a.grid(alpha=.3)
ax[3].fill_between(val.k, val.ari_bootstrap_p05, val.ari_bootstrap_medio, color='#1B365D', alpha=.15, label='P5 a média'); ax[3].legend(fontsize=8)
fig.suptitle(f"v2: índices de validação e estabilidade (K-means++ sobre {meta['n_componentes']} componentes principais; linha tracejada = k escolhido)", fontsize=11)
fig.tight_layout(); fig.savefig(F / '01_indices_validacao_v2.png', dpi=160); plt.close()

fig, ax = plt.subplots(figsize=(7.5, 9.8))
gj = json.load(open(R / '01_dados/brutos/brazil_states.geojson'))   # contorno dos estados (codeforamerica/click_that_hood)
for ft in gj['features']:
    g = ft['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys:
        for ring in poly:
            xs, ys = zip(*[(pt[0], pt[1]) for pt in ring]); ax.fill(xs, ys, facecolor='#F7F7F7', edgecolor='#9A9A9A', lw=0.5, zorder=0)
for a in ordem:
    s = d[d.arquetipo == a]; ax.scatter(s.longitude, s.latitude, s=4, color=cores[a], label=f"{a} · {s.nome_arquetipo.iloc[0]} (n={len(s)})")
r = d[d.codigo_ibge == 3304557]; ax.scatter(r.longitude, r.latitude, s=80, facecolors='none', edgecolors='black')
ax.annotate('Rio de Janeiro', (r.longitude.iloc[0], r.latitude.iloc[0]), xytext=(5, -12), textcoords='offset points', fontsize=8)
ax.set_aspect('equal'); ax.set_xlabel('longitude'); ax.set_ylabel('latitude')
ax.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.08), markerscale=3, frameon=False, ncol=1)
ax.set_title(f'Arquétipos municipais v2 (k = {K}; 5.570 municípios) — provisório', fontsize=11); fig.tight_layout(); fig.savefig(F / '02_mapa_arquetipos_v2.png', dpi=160); plt.close()

fig, ax = plt.subplots(figsize=(8, 6))
for a in ordem:
    s = d[d.arquetipo == a]; ax.scatter(s.CP1, s.CP2, s=4, alpha=.6, color=cores[a], label=a)
ax.scatter(r.CP1, r.CP2, s=80, facecolors='none', edgecolors='black'); ax.annotate('Rio', (r.CP1.iloc[0], r.CP2.iloc[0]), xytext=(5, 5), textcoords='offset points', fontsize=8)
ax.set_xlabel(f"CP1 ({meta['var_cp1']*100:.0f}% da variância)"); ax.set_ylabel(f"CP2 ({meta['var_cp2']*100:.0f}% da variância)")
ax.legend(fontsize=8, markerscale=3); ax.grid(alpha=.3); ax.set_title('v2: municípios no plano dos dois primeiros componentes principais', fontsize=11)
fig.tight_layout(); fig.savefig(F / '03_pca_arquetipos_v2.png', dpi=160); plt.close()

pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40); pd.set_option('display.max_colwidth', 80)
print(prof[['arquetipo', 'nome_arquetipo', 'n_municipios', 'populacao_total', 'n_capitais', 'v1_predominante', 'exemplos_maiores']].to_string(index=False))
print(tr.to_string()); print(trp.to_string()); print(het.to_string(index=False))
a1v1 = d[d.arquetipo_v1 == 'A1']
print('A1 do v1: % dos municípios e da população por arquétipo v2:'); print((a1v1.arquetipo.value_counts(normalize=True) * 100).round(1).to_dict(), (a1v1.groupby('arquetipo').populacao.sum() / a1v1.populacao.sum() * 100).round(1).to_dict())
