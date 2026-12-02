"""v2 - MCDA integrado: para cada arquétipo v2, ordenação por MAC x PROMETHEE II (perfis ILUSTRATIVOS) e SMAA.

C1 (MAC) e C2 (abatimento) vêm do modelo v2: C2 = soma do potencial_base dos municípios do arquétipo (agregado do arquétipo);
C1 = MAC do Rio (o modelo ainda não regionaliza preços). C3-C6 = notas PROVISÓRIAS de 05_mcda/matriz_desempenho.csv.
Alternativas = medidas calculáveis fora do Rio (com indicador de estoque) e com potencial > 0 no arquétipo.
Monte Carlo: CAPEX unitário das fichas (medidas_unitarias.csv) no lugar da decomposição de custo assumida pelo agente MCDA.
Nada aqui é resultado: pesos ilustrativos, notas provisórias, limiares provisórios. Saídas em 03_modelagem/v2/mcda/.
"""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd

V2 = Path(__file__).resolve().parent
R = V2.parents[1]; O = V2 / 'mcda'; O.mkdir(exist_ok=True)
sys.path.insert(0, str(R / '05_mcda'))
import mcda  # noqa: E402

SEMENTE = 20261201; N_MC = 3000
CRIT = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6']; SENT = ['min', 'max', 'max', 'max', 'max', 'max']
ROT = 'demonstração — pesos ilustrativos (não elicitados), notas C3–C6 provisórias, limiares provisórios'
ler = lambda f: pd.read_csv(f, encoding='utf-8-sig')
gravar = lambda df, n: df.to_csv(O / n, index=False, encoding='utf-8-sig')

md = ler(R / '05_mcda/matriz_desempenho.csv').set_index('id')
pf = ler(R / '05_mcda/perfis_pesos.csv')
perfis = {r.perfil: np.array([getattr(r, c) for c in CRIT], float) for r in pf.itertuples()}
bib = ler(V2 / 'biblioteca_v2.csv').set_index('id')
am = ler(V2 / 'saidas/macc_v2_arquetipo_medida.csv')
perf = ler(V2 / 'saidas/perfil_arquetipos_v2.csv').set_index('arquetipo')

# ---- decomposição de custo com o CAPEX das fichas (por unidade física; a razão K/C não depende da escala) ----
TAXA = mcda.PREMISSAS_MC['taxa_desconto_base']          # 8% — taxa de referência do agente MCDA, NÃO conferida no relatório do Rio
frc = lambda r, n: r * (1 + r) ** n / ((1 + r) ** n - 1)
dec = bib[['medida', 'calculavel', 'capex_unitario', 'capex_incremental_unitario', 'vida_util_anos', 'abatimento_unitario_t', 'mac_r_por_t']].copy()
dec['capex_usado'] = dec.capex_incremental_unitario.fillna(dec.capex_unitario)
dec['origem_capex'] = np.where(dec.capex_incremental_unitario.notna(), 'CAPEX incremental da ficha', 'CAPEX da tecnologia (ficha não informa o incremental)')
dec['custo_liquido_anual_unit'] = dec.mac_r_por_t * dec.abatimento_unitario_t                 # C0 = MAC × abatimento
dec['custo_capital_anual_unit'] = (dec.capex_usado * frc(TAXA, dec.vida_util_anos)).clip(lower=0)   # K0 = CAPEX × FRC(8%, vida útil)
dec['economia_liquida_anual_unit'] = dec.custo_capital_anual_unit - dec.custo_liquido_anual_unit      # E0 = K0 − C0 (resíduo; não vem da ficha)
dec['usa_capex_da_ficha'] = (dec.economia_liquida_anual_unit >= 0).astype(int)                        # E0 < 0: há OPEX não energético; cai na regra assumida
dec['status'] = np.where(dec.usa_capex_da_ficha == 1, 'provisório — K0 do CAPEX da ficha a 8% a.a.; E0 obtido por resíduo para fechar com o MAC da Tabela 2',
                         'provisório — decomposição assumida do agente MCDA (CAPEX da ficha incompatível com C0 = K0 − E0)')
dec.loc[dec.capex_incremental_unitario < 0, 'status'] += '; CAPEX incremental negativo tratado como zero'
dec.loc[16, 'status'] += '; CAPEX é por berço, não por escala (não usado fora do Rio)'
gravar(dec.reset_index(), 'decomposicao_custo_capex_fichas.csv')

def limiares(col):
    p = float(np.percentile(col, 90) - np.percentile(col, 10))
    return {'tipo': 'linear', 'q': 0.05 * p, 'p': p}

rk, taus, fun, smaa_l, mat_l, app = [], [], [], [], [], {}
for k_arq, (a, g) in enumerate(am.groupby('arquetipo')):
    g = g[(g.id_medida.map(bib.calculavel) == 1) & (g.potencial_base_t > 0)].sort_values('id_medida')
    ids = g.id_medida.to_numpy(); m = len(ids)
    X = np.column_stack([g.mac_r_tco2e.to_numpy(float), g.potencial_base_t.to_numpy(float)] + [md.loc[ids, c].to_numpy(float) for c in CRIT[2:]])
    F = [limiares(X[:, 0]), limiares(X[:, 1])] + [{'tipo': 'v', 'p': 4.0}] * 4
    for c, s, f in zip(CRIT, SENT, F):
        fun.append(dict(arquetipo=a, criterio=c, sentido=s, tipo=f['tipo'], q=f.get('q', 0.0), p=f['p'], status='provisório'))
    for j, i in enumerate(ids):
        mat_l.append(dict(arquetipo=a, id=i, medida=bib.medida[i], **dict(zip(CRIT, X[j])), fonte_C1='MAC do Rio (Tabela 2), sem regionalização', fonte_C2='modelo v2, potencial_base agregado do arquétipo',
                          fonte_C3_a_C6='05_mcda/matriz_desempenho.csv (notas do agente MCDA)', status='provisório'))
    pos_mac = mcda.posicoes(X[:, 0], maior_melhor=False)
    res = {n: mcda.promethee2(X, w, SENT, F) for n, w in perfis.items()}
    for j, i in enumerate(ids):
        linha = dict(arquetipo=a, nome_arquetipo=perf.nome_arquetipo[a], id=i, medida=bib.medida[i], mac_r_por_t=X[j, 0], abatimento_arquetipo_t_ano=X[j, 1], pos_MAC=int(pos_mac[j]))
        for n in perfis:
            linha[f'pos_PROMETHEE | {n}'] = int(res[n]['posicao'][j]); linha[f'fluxo_liquido | {n}'] = round(float(res[n]['fluxo_liquido'][j]), 5)
        linha['status'] = ROT; rk.append(linha)
    for n in perfis:
        taus.append(dict(arquetipo=a, perfil=n, n_medidas=m, tau_MAC_x_PROMETHEE=mcda.kendall_tau(pos_mac, res[n]['posicao']),
                         medidas_que_mudam_3_ou_mais_posicoes=int((np.abs(pos_mac - res[n]['posicao']) >= 3).sum()),
                         top3_MAC_que_ficam_no_top3=int(((pos_mac <= 3) & (res[n]['posicao'] <= 3)).sum()), status=ROT))
    # ---- Monte Carlo com CAPEX das fichas e SMAA (pesos uniformes no simplex) ----
    med = pd.DataFrame({'id': ids, 'medida': bib.medida[ids].to_numpy(), 'setor': bib.setor[ids].to_numpy(), 'mac': X[:, 0], 'abatimento': X[:, 1]})
    qtd = X[:, 1] / dec.abatimento_unitario_t[ids].to_numpy()                       # unidades físicas equivalentes no arquétipo
    usa = dec.usa_capex_da_ficha[ids].to_numpy() == 1
    med['custo_capital_anual'] = np.where(usa, dec.custo_capital_anual_unit[ids].to_numpy() * qtd, np.nan)
    med['economia_energia_anual'] = np.where(usa, dec.economia_liquida_anual_unit[ids].to_numpy() * qtd, np.nan)
    med['vida_util'] = dec.vida_util_anos[ids].to_numpy(float)
    mc = mcda.monte_carlo_macc(med, n=N_MC, seed=SEMENTE + k_arq)
    assert np.allclose(mc['decomposicao'].custo_capital_anual - mc['decomposicao'].economia_energia_anual, X[:, 0] * X[:, 1])
    ORD = X[:, 2:]
    def fabrica():
        est = {'i': 0}
        def gera(rng):
            i = est['i'] % N_MC; est['i'] += 1
            u = rng.random(ORD.shape)                      # PROVISÓRIO: nota ordinal sobe ou desce 1 nível com prob. 0,25 para cada lado
            return np.column_stack([mc['mac'][i], mc['abatimento'][i], np.clip(ORD + np.where(u < .25, -1, np.where(u > .75, 1, 0)), 1, 5)])
        return gera
    sm = mcda.smaa(fabrica(), mcda.amostrador_pesos_simplex(6), lambda M, w: mcda.promethee2(M, w, SENT, F)['fluxo_liquido'], n=N_MC, seed=SEMENTE + 100 + k_arq)
    acc = sm['aceitabilidade']
    for j, i in enumerate(ids):
        smaa_l.append(dict(arquetipo=a, id=i, medida=bib.medida[i], b_pos1=acc[j, 0], aceit_top3=acc[j, :3].sum(), posicao_media=sm['posicao_media'][j],
                           mac_p05=np.percentile(mc['mac'][:, j], 5), mac_p50=np.percentile(mc['mac'][:, j], 50), mac_p95=np.percentile(mc['mac'][:, j], 95),
                           prob_mac_negativo=(mc['mac'][:, j] < 0).mean(), n_iteracoes=N_MC, custo_no_monte_carlo='CAPEX da ficha' if usa[j] else 'decomposição assumida',
                           status=ROT + '; distribuições do Monte Carlo provisórias'))
    app[a] = dict(ids=[int(i) for i in ids], c2=[float(v) for v in X[:, 1]],
                  conferencia_python=dict(pos_mac=[int(v) for v in pos_mac], pos_promethee_pesos_iguais=[int(v) for v in res['Pesos iguais']['posicao']],
                                          fluxo_liquido_pesos_iguais=[round(float(v), 6) for v in res['Pesos iguais']['fluxo_liquido']]))

rk = pd.DataFrame(rk); taus = pd.DataFrame(taus); sm_df = pd.DataFrame(smaa_l)
gravar(rk, 'ranking_mac_vs_promethee_por_arquetipo.csv'); gravar(taus, 'kendall_tau_por_arquetipo.csv')
gravar(pd.DataFrame(fun), 'funcoes_preferencia_por_arquetipo.csv'); gravar(pd.DataFrame(mat_l), 'matriz_desempenho_v2_por_arquetipo.csv')
gravar(sm_df.round(5), 'smaa_aceitabilidade_por_arquetipo.csv')
# insumo da aplicação web (o JavaScript refaz o PROMETHEE II e confere com conferencia_python)
ids_calc = [int(i) for i in bib.index[bib.calculavel == 1]]
json.dump(dict(aviso='pesos ilustrativos, notas provisórias', criterios=CRIT, sentidos=SENT, pesos_iguais=[1 / 6] * 6,
               notas={str(i): [int(md.loc[i, c]) for c in CRIT[2:]] for i in ids_calc}, mac={str(i): float(bib.mac_r_por_t[i]) for i in ids_calc},
               limiares='C1 e C2: linear, p = P90 − P10 da carteira do arquétipo, q = 5% de p; C3–C6: em V, p = 4', arquetipos=app),
          open(O / 'mcda_app.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30); pd.set_option('display.max_colwidth', 45)
print(dec.reset_index()[['id', 'calculavel', 'origem_capex', 'custo_capital_anual_unit', 'custo_liquido_anual_unit', 'economia_liquida_anual_unit', 'usa_capex_da_ficha']].round(1).to_string(index=False))
piv = rk.pivot(index='id', columns='arquetipo', values='pos_PROMETHEE | Pesos iguais'); pm = rk.pivot(index='id', columns='arquetipo', values='pos_MAC')
print('== posição por MAC =='); print(pm.to_string()); print('== posição PROMETHEE II, pesos iguais =='); print(piv.to_string())
print(taus.pivot(index='arquetipo', columns='perfil', values='tau_MAC_x_PROMETHEE').round(3).to_string())
print(sm_df.sort_values(['arquetipo', 'b_pos1'], ascending=[True, False]).groupby('arquetipo').head(3)[['arquetipo', 'id', 'medida', 'b_pos1', 'aceit_top3', 'posicao_media']].round(3).to_string(index=False))
