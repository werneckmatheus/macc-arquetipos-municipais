"""Gera tabelas, figuras e planilha dos arquétipos preliminares (k=7)."""
from pathlib import Path
import pandas as pd, numpy as np, json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = Path(__file__).resolve().parents[2]; S = R/'03_modelagem/saidas'; F = R/'03_modelagem/figuras'
d = pd.read_pickle(S/'_tmp_resultado.pkl'); meta = json.load(open(S/'_tmp_meta.json'))
load = pd.read_pickle(S/'_tmp_cargas.pkl'); var = pd.read_pickle(S/'_tmp_var.pkl'); val = pd.read_pickle(S/'_tmp_val.pkl')
# nomes atribuídos após inspeção dos perfis (rodada k=7, random_state=42)
NOMES = {6:('A1','Grandes centros urbanos e metrópoles'), 5:('A2','Polos industriais'),
         1:('A3','Cidades médias e polos regionais de serviços'), 2:('A4','Municípios do agronegócio de renda alta'),
         0:('A5','Municípios em urbanização, de baixa renda e saneamento parcial'),
         3:('A6','Municípios rurais de baixa renda e saneamento precário'), 4:('A7','Municípios agropecuários de baixa densidade (inclui fronteira amazônica)')}
d['arquetipo'] = d.cluster_kmeans.map(lambda c: NOMES[c][0]); d['nome_arquetipo'] = d.cluster_kmeans.map(lambda c: NOMES[c][1])
d['uf'] = d['uf']; ordem = [NOMES[c][0] for c in sorted(NOMES, key=lambda c: NOMES[c][0])]
med = ['populacao','densidade_hab_km2','pct_pop_urbana','pib_per_capita','pct_vab_agro','pct_emp_industria_2010','pct_esgoto_rede','pct_agua_rede','pct_lixo_coletado']
prof = d.groupby(['arquetipo','nome_arquetipo']).agg(n_municipios=('codigo_ibge','size'), populacao_total=('populacao','sum')).reset_index()
prof = prof.merge(d.groupby('arquetipo')[med].median().add_prefix('mediana_').reset_index(), on='arquetipo')
prof['exemplos (maiores)'] = prof.arquetipo.map(lambda a: ', '.join(d[d.arquetipo==a].sort_values('populacao',ascending=False).nome.head(6)))
prof['regioes (% dos municípios)'] = prof.arquetipo.map(lambda a: '; '.join(f"{k} {v:.0f}%" for k,v in (d[d.arquetipo==a].regiao.value_counts(normalize=True)*100).items() if v>=5))
cols = ['codigo_ibge','nome','uf','regiao','capital','arquetipo','nome_arquetipo']+meta['variaveis']+med[:2]+['pib_per_capita','imputado_pct_emp_industria_2010','cluster_ward','cluster_gmm','CP1','CP2','latitude','longitude']
cols = list(dict.fromkeys(cols)); mun = d[cols].sort_values(['uf','nome'])
mun.to_csv(S/'arquetipos_municipios_preliminar.csv', index=False, encoding='utf-8-sig')
# figuras
cores = dict(zip(ordem, ['#1B365D','#8E44AD','#2E86C1','#E67E22','#16A085','#C0392B','#B7950B']))
fig, ax = plt.subplots(1,3, figsize=(13,3.6))
for a,(c,t) in zip(ax,[('silhueta','Silhueta (maior = melhor)'),('calinski_harabasz','Calinski-Harabasz (maior = melhor)'),('davies_bouldin','Davies-Bouldin (menor = melhor)')]):
    a.plot(val.k, val[c], marker='o', color='#1B365D'); a.axvline(7, ls='--', color='#C0392B', lw=1); a.set_title(t, fontsize=10); a.set_xlabel('número de grupos (k)'); a.grid(alpha=.3)
fig.suptitle('Índices de validação da clusterização (K-means++ sobre componentes principais)', fontsize=11); fig.tight_layout(); fig.savefig(F/'01_indices_validacao.png', dpi=160); plt.close()
fig, ax = plt.subplots(figsize=(7.5,9.5))
gj = json.load(open(R/'01_dados/brutos/brazil_states.geojson'))   # contorno dos estados (codeforamerica/click_that_hood)
for ft in gj['features']:
    g = ft['geometry']; polys = g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for poly in polys:
        for ring in poly:
            xs, ys = zip(*[(pt[0], pt[1]) for pt in ring]); ax.fill(xs, ys, facecolor='#F7F7F7', edgecolor='#9A9A9A', lw=0.5, zorder=0)
for a in ordem:
    s = d[d.arquetipo==a]; ax.scatter(s.longitude, s.latitude, s=4, color=cores[a], label=f"{a} · {s.nome_arquetipo.iloc[0]} (n={len(s)})")
r = d[d.codigo_ibge==3304557]; ax.scatter(r.longitude, r.latitude, s=80, facecolors='none', edgecolors='black'); ax.annotate('Rio de Janeiro', (r.longitude.iloc[0], r.latitude.iloc[0]), xytext=(5,-12), textcoords='offset points', fontsize=8)
fn = d[d.codigo_ibge==2605459]
if len(fn): ax.annotate('Fernando de Noronha (PE)', (fn.longitude.iloc[0], fn.latitude.iloc[0]), xytext=(-60,10), textcoords='offset points', fontsize=7)
ax.set_aspect('equal'); ax.set_xlabel('longitude'); ax.set_ylabel('latitude'); ax.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5,-0.08), markerscale=3, frameon=False, ncol=1)
ax.set_title('Arquétipos municipais preliminares (k = 7)', fontsize=11); fig.tight_layout(); fig.savefig(F/'02_mapa_arquetipos.png', dpi=160); plt.close()
fig, ax = plt.subplots(figsize=(8,6))
for a in ordem:
    s = d[d.arquetipo==a]; ax.scatter(s.CP1, s.CP2, s=4, alpha=.6, color=cores[a], label=a)
ax.scatter(r.CP1, r.CP2, s=80, facecolors='none', edgecolors='black'); ax.annotate('Rio', (r.CP1.iloc[0], r.CP2.iloc[0]), xytext=(5,5), textcoords='offset points', fontsize=8)
ax.set_xlabel(f"CP1 ({var.variancia_explicada[0]*100:.0f}% da variância)"); ax.set_ylabel(f"CP2 ({var.variancia_explicada[1]*100:.0f}% da variância)")
ax.legend(fontsize=8, markerscale=3); ax.grid(alpha=.3); ax.set_title('Municípios no plano dos dois primeiros componentes principais', fontsize=11)
fig.tight_layout(); fig.savefig(F/'03_pca_arquetipos.png', dpi=160); plt.close()
# planilha
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.utils import get_column_letter
H = PatternFill('solid', fgColor='1B365D'); HF = Font(name='Arial', bold=True, color='FFFFFF'); NF = Font(name='Arial', size=10)
wb = Workbook(); ws = wb.active; ws.title = 'Leia-me'
txt = ["Arquétipos municipais preliminares — Etapa 2 da tese (versão exploratória)", "",
 "O que é: agrupamento dos municípios brasileiros em 7 arquétipos por K-means++ sobre componentes principais (PCA).",
 f"Variáveis usadas ({len(meta['variaveis'])}): " + ', '.join(meta['variaveis']) + '.',
 f"PCA: {meta['n_componentes']} componentes retidos (≥ 85% da variância).",
 f"Municípios classificados: {len(d)} de 5.570 (33 sem dados do Censo 2022 na base usada e 1 criado após o Censo ficam para a versão final).",
 "Concordância entre métodos (índice de Rand ajustado): K-means × Ward = %.2f; K-means × GMM = %.2f." % (meta['ARI_kmeans_ward'], meta['ARI_kmeans_gmm']), "",
 "Achados desta rodada:",
 "• Os índices estatísticos (Silhueta, Calinski-Harabasz, Davies-Bouldin) favorecem 4–5 grupos; k = 7 foi escolhido por interpretabilidade, dentro da faixa prevista na proposta (7–12).",
 "• A silhueta é baixa (~0,2): os municípios formam um contínuo, não grupos nítidos. Isso reforça a necessidade da validação externa (H2).",
 "• O arquétipo A1 concentra cerca de 640 municípios e mais de 130 milhões de habitantes; ele deve se dividir quando entrarem emissões (SEEG), frota e REGIC.", "",
 "Limitações (versão preliminar):",
 "• Censo 2022 e PIB 2021 vêm de uma compilação pública do SIDRA/IBGE no GitHub (nathan0werner/gs-mlam-saneamento-municipios); na versão final, baixar direto do SIDRA.",
 "• Emprego industrial vem do Atlas Brasil 2010 (pacote abjData); deve ser substituído por RAIS ou VAB industrial do PIB municipal.",
 "• Ainda faltam: emissões setoriais (SEEG Municípios), frota (SENATRAN), hierarquia urbana (REGIC), uso do solo (MapBiomas) e capacidade fiscal (Siconfi).",
 "• Nomes dos arquétipos atribuídos pela inspeção dos perfis medianos (aba Perfil_arquetipos)."]
for t in txt: ws.append([t])
ws['A1'].font = Font(name='Arial', bold=True, size=13, color='1B365D'); ws.column_dimensions['A'].width = 150
for row in ws.iter_rows(min_row=2):
    for c in row: c.font = NF
def add(name, df, widths=None, fmt=None):
    w = wb.create_sheet(name)
    for row in dataframe_to_rows(df, index=False, header=True): w.append(row)
    for c in w[1]: c.fill = H; c.font = HF; c.alignment = Alignment(wrap_text=True, vertical='center')
    for row in w.iter_rows(min_row=2):
        for c in row:
            c.font = NF
            if isinstance(c.value, float): c.number_format = fmt or '#,##0.00'
    for i, col in enumerate(df.columns, 1): w.column_dimensions[get_column_letter(i)].width = (widths or {}).get(col, max(12, min(45, len(str(col))+4)))
    w.freeze_panes = 'C2'; w.auto_filter.ref = w.dimensions; return w
add('Municipios', mun, {'nome':28,'nome_arquetipo':45})
add('Perfil_arquetipos', prof, {'nome_arquetipo':45,'exemplos (maiores)':70,'regioes (% dos municípios)':40})
add('Validacao_k', val.round(4)); add('PCA_cargas', load.round(3).reset_index().rename(columns={'index':'variavel'}))
add('PCA_variancia', var.round(4))
wb.save(S/'Arquetipos_preliminar.xlsx')
print(prof[['arquetipo','nome_arquetipo','n_municipios','populacao_total','exemplos (maiores)','regioes (% dos municípios)']].to_string())
print(d[d.codigo_ibge==3304557][['arquetipo','nome_arquetipo']])
