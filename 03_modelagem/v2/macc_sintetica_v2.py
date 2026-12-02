"""v2 - MACC sintética por município: potencial = abatimento unitário × estoque local elegível, limitado por tetos.

    qtd(i,m)       = estoque(i,m) × coef(m)                 coef calibrado no Rio = quantidade do Rio ÷ estoque do Rio
    potencial(i,m) = abatimento_unitario(m) × qtd(i,m) × elegibilidade(arquétipo v2, m)
    teto 1         : potencial(i,m) <= emissões SEEG do subsetor correspondente no município (quando o dado é positivo)
    teto 2         : soma das medidas do mesmo subsetor <= emissões SEEG do subsetor (redução proporcional)

Duas referências, lado a lado:
    potencial_base = coef da ESCALA BASE do Rio (Tabela 2)        -> coluna de referência (potencial_tco2e_ano)
    potencial_teto = coef do TETO do Scale-Up do Rio (Tabela 4)   -> potencial técnico máximo
O MAC é o do Rio (sem preços regionais). Tudo aqui é PROVISÓRIO: indicadores de estoque são proxies (ver coluna status).

Uso: python macc_sintetica_v2.py            (roda o modelo, as checagens e a validação externa)
     python macc_sintetica_v2.py --sem-validacao
"""
from pathlib import Path
import ast
import subprocess
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from regras_v2 import preencher_tetos, POP_MIN, POP_MIN_FONTE, TETOS

V2 = Path(__file__).resolve().parent
R = V2.parents[1]; S = V2 / 'saidas'; S.mkdir(exist_ok=True)
RIO = 3304557
ler = lambda f, **k: pd.read_csv(f, encoding='utf-8-sig', **k)
gravar = lambda df, f: df.to_csv(f, index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- insumos
base = ler(V2 / 'base_municipal_v2.csv')
arq = ler(V2 / 'arquetipos_v2.csv')[['codigo_ibge', 'arquetipo', 'nome_arquetipo']]
base = base.merge(arq, on='codigo_ibge', validate='1:1')
SEM_TETO_SEEG = {c: int(base[c].isna().sum()) for c in TETOS}
base = preencher_tetos(base)          # teto substituto onde o SEEG municipal não é positivo (provisório)
lib = ler(V2 / 'medidas_unitarias.csv')
perfil = ler(S / 'perfil_arquetipos_v2.csv')
ARQ = sorted(perfil.arquetipo)
rio = base[base.codigo_ibge == RIO].iloc[0]

# RSU coletado: per capita do Rio (3.285.000 t/ano ÷ população com coleta = 1,46 kg/hab·dia, inclui lixo público) aplicado a todos.
# PROVISÓRIO: o valor nacional de ~1,04 kg/hab·dia citado no relatório de transferência é "de memória" e NÃO foi usado.
RSU_PC_RIO = float(lib.loc[lib.id == 18, 'qtd_teto_scaleup_rio'].iloc[0]) / rio.pop_com_coleta
base['rsu_coletado_t_ano'] = base.pop_com_coleta * RSU_PC_RIO
rio = base[base.codigo_ibge == RIO].iloc[0]

# competência e elegibilidade do v1 (lista MED), lidas sem executar o script do v1
src = (R / '03_modelagem/scripts/04_planilhas_metodos_e_modelo.py').read_text(encoding='utf-8')
MED = next(ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'MED')
ELE_V1 = {m[0]: dict(zip(['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7'], m[4].split())) for m in MED}
COMP = {m[0]: m[5] for m in MED}

# ---------------------------------------------------------------- elegibilidade v2 (PROVISÓRIA)
# Regra explícita: cada arquétipo v2 herda as regras S/C/N do arquétipo v1 de onde vem a maior parte dos seus municípios
# (v1_predominante em perfil_arquetipos_v2.csv). Nenhuma regra nova foi criada.
HERDA = dict(zip(perfil.arquetipo, perfil.v1_predominante))
tr = ler(S / 'transicao_v1_v2_municipios.csv').set_index('arquetipo_v1')
mapa = pd.DataFrame([dict(arquetipo_v2=a, nome_arquetipo_v2=perfil.set_index('arquetipo').nome_arquetipo[a], regras_herdadas_do_v1=HERDA[a],
                          pct_municipios_vindos_desse_v1=round(100 * tr.loc[HERDA[a], a] / tr.loc['Total', a], 1),
                          criterio='arquétipo v1 predominante (maior nº de municípios) na tabela de transição',
                          status='provisório — regras do v1 ainda não conferidas com as fichas do Anexo III', fonte='lista MED do v1 (04_planilhas_metodos_e_modelo.py)') for a in ARQ])
gravar(mapa, V2 / 'mapeamento_elegibilidade_v1_v2.csv')
ele = pd.DataFrame([dict(id=i, medida=lib.set_index('id').medida[i], **{a: ELE_V1[i][HERDA[a]] for a in ARQ},
                         status='provisório', fonte='regras S/C/N do v1 herdadas via mapeamento_elegibilidade_v1_v2.csv') for i in lib.id])
ele['pop_minima'] = ele.id.map(POP_MIN); ele['fonte_pop_minima'] = np.where(ele.pop_minima.notna(), POP_MIN_FONTE, '')
gravar(ele, V2 / 'elegibilidade_v2.csv')
ELE = ele.set_index('id')[ARQ]

# ---------------------------------------------------------------- biblioteca v2
# indicador de estoque: o do relatório de transferência, exceto esgoto (id 20), em que há dado por tipo de esgotamento no Censo
IND = dict(zip(lib.id, lib.indicador_estoque_local))
IND[20] = 'pop_esgoto_precario'
PASS, CARGA, DISP, EFL = 'teto_seeg_transp_passageiros', 'teto_seeg_transp_carga', 'teto_seeg_disposicao_final', 'teto_seeg_efluentes_domesticos'
TETO = {**{i: PASS for i in (1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12)}, 8: CARGA, 18: DISP, 19: DISP, 20: EFL, 21: EFL}
# 13 e 14 abatem eletricidade da rede (fator do SIN): o SEEG municipal não tem subsetor de consumo de eletricidade -> sem teto.
# 15, 16, 17 e 22 estão pendentes e também não têm subsetor municipal confiável.
NOME_TETO = {PASS: 'SEEG 14 — Energia/Transportes/passageiros', CARGA: 'SEEG 14 — Energia/Transportes/carga',
             DISP: 'SEEG 14 — Resíduos/disposição final', EFL: 'SEEG 14 — Resíduos/efluentes líquidos domésticos'}
L = lib.set_index('id')
bib = []
for i in lib.id:
    ind = IND[i]; calc = ind != 'pendente'
    est_rio = float(rio[ind]) if calc else np.nan
    cb = L.qtd_escala_base_rio[i] / est_rio if calc else np.nan
    ct = L.qtd_teto_scaleup_rio[i] / est_rio if calc else np.nan
    fix_b = fix_t = np.nan; obs = ''
    if i == 20:
        # Esgoto: a quantidade do relatório (1,5 mi e 2,16 mi hab) não tem lastro no Censo do Rio, então o coeficiente NÃO pode ser
        # calibrado no Rio. Teto = 100% do estoque local; base = mesma razão base/teto do relatório (1.500.000 ÷ 2.161.506 = 0,694).
        ct = 1.0; cb = L.qtd_escala_base_rio[i] / L.qtd_teto_scaleup_rio[i]
        obs = 'DECISÃO DO AUTOR (dez/2026): o Rio usa a regra geral (estoque do Censo 2022), como os demais municípios; não reproduz a Tabela 2/4 (213.305 t), cuja quantidade (1,5 mi hab) não tem lastro no Censo. Ver esgoto_rio_dois_valores.csv.'
    if not calc:
        fix_b, fix_t = L.qtd_escala_base_rio[i], L.qtd_teto_scaleup_rio[i]
        obs = 'Sem indicador nacional: só o Rio tem valor (quantidade do relatório); demais municípios ficam vazios.'
    bib.append(dict(id=i, medida=L.medida[i], setor=L.setor[i], unidade_fisica=L.unidade_fisica[i], indicador_estoque_local=ind,
                    calculavel=int(calc), estoque_rio=est_rio, qtd_base_rio=L.qtd_escala_base_rio[i], qtd_teto_rio=L.qtd_teto_scaleup_rio[i],
                    coef_base=cb, coef_teto=ct, qtd_fixa_rio_base=fix_b, qtd_fixa_rio_teto=fix_t,
                    abatimento_unitario_t=L.abatimento_unitario_t_por_unidade[i], mac_r_por_t=L.mac_r_por_t[i],
                    abat_base_tabela2_t=L.abat_base_tabela2_t[i], abat_scaleup_tabela4_t=L.abat_scaleup_tabela4_t[i],
                    coluna_teto_seeg=TETO.get(i, ''), subsetor_seeg=NOME_TETO.get(TETO.get(i, ''), 'sem teto municipal'),
                    competencia=COMP[i], capex_unitario=L.capex_unitario[i], capex_incremental_unitario=L.capex_incremental_unitario[i], vida_util_anos=L.vida_util_anos[i],
                    fonte=L.fonte[i], status=('provisório — ' + L.tipo_indicador[i] if calc else 'pendente — sem indicador de estoque local'), observacao=obs))
bib = pd.DataFrame(bib)
bib.loc[bib.id == 20, 'status'] = 'provisório — estoque por tipo de esgotamento (Censo 2022, domicílios); fator só vale para soluções precárias'
bib.loc[bib.id.isin([18, 19]), 'status'] += '; per capita de RSU do Rio aplicado a todos'
gravar(bib, V2 / 'biblioteca_v2.csv')
B = bib.set_index('id')

# ---------------------------------------------------------------- cálculo
n = len(base); eh_rio = (base.codigo_ibge == RIO).to_numpy()
blocos = []
for i in bib.id:
    b = B.loc[i]
    el = base.arquetipo.map(ELE.loc[i]).to_numpy()
    if i in POP_MIN: el = np.where(base.populacao.to_numpy() < POP_MIN[i], 'N', el)      # porte mínimo (provisório)
    e = (el != 'N').astype(float)
    if b.calculavel:
        est = base[b.indicador_estoque_local].to_numpy(float)
        qb, qt = est * b.coef_base, est * b.coef_teto
    else:
        est = np.full(n, np.nan); qb = np.full(n, np.nan); qt = np.full(n, np.nan)
    if pd.notna(b.qtd_fixa_rio_base):                 # Rio: medidas pendentes e exceção do esgoto
        qb = np.where(eh_rio, b.qtd_fixa_rio_base, qb); qt = np.where(eh_rio, b.qtd_fixa_rio_teto, qt)
    pb, pt = b.abatimento_unitario_t * qb * e, b.abatimento_unitario_t * qt * e
    pb = np.where(e == 0, 0.0, pb); pt = np.where(e == 0, 0.0, pt)      # não elegível = 0 mesmo sem indicador
    teto = base[b.coluna_teto_seeg].to_numpy(float) if b.coluna_teto_seeg else np.full(n, np.nan)
    d = pd.DataFrame({'codigo_ibge': base.codigo_ibge, 'nome': base.nome, 'uf': base.uf, 'arquetipo': base.arquetipo, 'id_medida': i, 'medida': b.medida,
                      'setor': b.setor, 'elegibilidade': el, 'indicador_estoque_local': b.indicador_estoque_local, 'estoque_local': est,
                      'qtd_base': qb, 'qtd_teto': qt, 'potencial_base_bruto': pb, 'potencial_teto_bruto': pt,
                      'coluna_teto_seeg': b.coluna_teto_seeg, 'teto_seeg_t': teto})
    if i == 20:   # variantes do esgoto: estoque do Censo no Rio e limite superior "sem rede" em todos
        e_c = base.pop_esgoto_precario.to_numpy(float); e_s = base.pop_sem_rede_esgoto.to_numpy(float)
        d['potencial_base_estoque_censo'] = b.abatimento_unitario_t * e_c * b.coef_base * e
        d['potencial_teto_estoque_censo'] = b.abatimento_unitario_t * e_c * b.coef_teto * e
        d['potencial_base_sem_rede_limite_superior'] = b.abatimento_unitario_t * e_s * b.coef_base * e
        d['potencial_teto_sem_rede_limite_superior'] = b.abatimento_unitario_t * e_s * b.coef_teto * e
    blocos.append(d)
r = pd.concat(blocos, ignore_index=True)

tv = r.teto_seeg_t.notna(); com = r.coluna_teto_seeg != ''
ch = [r.codigo_ibge, r.coluna_teto_seeg]
# --- escala base: teto por medida e, depois, redução proporcional se a soma do subsetor passar do teto
bb = r.potencial_base_bruto
p1b = np.where(tv & (bb > r.teto_seeg_t), r.teto_seeg_t, bb)
r['limitado_medida_base'] = (tv & (bb > r.teto_seeg_t)).astype(int)
r['_p1'] = p1b
soma = r._p1.where(com).groupby(ch).transform('sum')
fb = pd.Series(1.0, index=r.index); m_ = com & tv & (soma > r.teto_seeg_t)
fb[m_] = r.teto_seeg_t[m_] / soma[m_]
r['fator_teto_subsetor_base'] = fb
r['potencial_base'] = r._p1 * fb
r['limitado_subsetor_base'] = ((fb < 1) & (r._p1 > 0)).astype(int)
# --- teto do Scale-Up: parte da escala base (já dentro do teto) e distribui a folga que resta no subsetor em proporção
#     ao acréscimo de cada medida. Assim o teto nunca fica abaixo da base (defeito D3 da verificação).
bt = r.potencial_teto_bruto
p1t = np.where(tv & (bt > r.teto_seeg_t), r.teto_seeg_t, bt)
r['limitado_medida_teto'] = (tv & (bt > r.teto_seeg_t)).astype(int)
extra = (pd.Series(p1t, index=r.index) - r.potencial_base).clip(lower=0)
r['_ex'] = extra
s_base = r.potencial_base.where(com).groupby(ch).transform('sum'); s_ex = r._ex.where(com).groupby(ch).transform('sum')
ft = pd.Series(1.0, index=r.index); m_ = com & tv & (s_ex > 0)
ft[m_] = np.minimum(1.0, (r.teto_seeg_t[m_] - s_base[m_]).clip(lower=0) / s_ex[m_])
r['fator_teto_subsetor_teto'] = ft
r['potencial_teto'] = np.where(pd.Series(p1t, index=r.index).isna(), np.nan, r.potencial_base + extra * ft)
r['limitado_subsetor_teto'] = ((ft < 1) & (extra > 0)).astype(int)
r = r.drop(columns='_ex')
r = r.drop(columns='_p1')
for c in [c for c in r.columns if 'estoque_censo' in c or 'limite_superior' in c]:      # mesmas regras de teto por medida nas variantes do esgoto
    r[c] = np.where(r.teto_seeg_t.notna() & (r[c] > r.teto_seeg_t), r.teto_seeg_t, r[c])

# potencial_teto líquido das sobreposições descritas na Seção 5.1.2 do relatório do Rio (ver RELATORIO_TRANSFERENCIA.md)
w = r.pivot(index='codigo_ibge', columns='id_medida', values='potencial_teto'); wb_ = r.pivot(index='codigo_ibge', columns='id_medida', values='potencial_base')
liq = w.copy()
liq[1] = np.where(w[2].fillna(0) > 0, 0.0, w[1])                                   # e-BRT engloba o BRT Euro VI
liq[7] = np.where(w[6].fillna(0) > 0, np.minimum(w[7], wb_[7]), w[7])              # incremento dos eletropostos é dupla contagem com táxis
liq[19] = np.where(w[18].fillna(0) > 0, (w[19] - wb_[19]).clip(lower=0), w[19])    # Lixo Zero no teto engloba a escala base da biometanização
liq[21] = np.where(w[20].fillna(0) > 0, w[21] * 0.0124 / 0.45028, w[21])           # do Morar Carioca só o vetor elétrico
liq.loc[RIO, 22] = w.loc[RIO, 22] - 35706                                          # ajuste de horizonte do Refloresta (só Rio; valor do relatório)
r = r.merge(liq.stack(future_stack=True).rename('potencial_teto_liquido_sobreposicoes').reset_index(), on=['codigo_ibge', 'id_medida'])

r['potencial_tco2e_ano'] = r.potencial_base                    # REFERÊNCIA do v2 = escala base (comparável à Tabela 2 e ao v1)
r['mac_r_tco2e'] = r.id_medida.map(B.mac_r_por_t)
r['custo_anual_base_r'] = r.potencial_base * r.mac_r_tco2e
r['custo_anual_teto_r'] = r.potencial_teto * r.mac_r_tco2e
r['competencia'] = r.id_medida.map(B.competencia)
st = r.id_medida.map(B.status)
r['status'] = np.where(r.elegibilidade == 'N', 'não elegível (arquétipo ou porte mínimo) — regra provisória', np.where(r.potencial_base.isna(), 'pendente — sem indicador de estoque local',
               np.where((r.codigo_ibge == RIO) & r.id_medida.map(B.qtd_fixa_rio_base).notna(), 'Rio: quantidade do relatório (Tabela 2/4) — medida sem indicador nacional', st)))
r['fonte'] = 'medidas_unitarias.csv (' + r.id_medida.map(B.fonte) + '); base_municipal_v2.csv'
r = r.sort_values(['codigo_ibge', 'id_medida']).reset_index(drop=True)
gravar(r, V2 / 'macc_sintetica_v2_municipios.csv')
# cópia com o teto na coluna que o validacao.py lê
gravar(r.assign(potencial_tco2e_ano=r.potencial_teto)[['codigo_ibge', 'nome', 'uf', 'arquetipo', 'id_medida', 'medida', 'setor', 'potencial_tco2e_ano', 'mac_r_tco2e', 'status']],
       S / 'macc_sintetica_v2_municipios_teto_para_validacao.csv')

# ---------------------------------------------------------------- resumos
pop = base.set_index('codigo_ibge').populacao
tot = r.groupby(['codigo_ibge', 'nome', 'uf', 'arquetipo']).agg(potencial_base=('potencial_base', 'sum'), potencial_teto=('potencial_teto', 'sum'),
        potencial_teto_liquido=('potencial_teto_liquido_sobreposicoes', 'sum'), custo_base=('custo_anual_base_r', 'sum'), custo_teto=('custo_anual_teto_r', 'sum'),
        medidas_com_potencial=('potencial_base', lambda s: int((s > 0).sum()))).reset_index()
tot['populacao'] = tot.codigo_ibge.map(pop)
tot['mac_medio_base'] = tot.custo_base / tot.potencial_base; tot['t_por_mil_hab_base'] = 1000 * tot.potencial_base / tot.populacao; tot['t_por_mil_hab_teto'] = 1000 * tot.potencial_teto / tot.populacao
mun = r[r.competencia.str.startswith('Municipal')].groupby('codigo_ibge').potencial_base.sum() / r.groupby('codigo_ibge').potencial_base.sum()
tot['pct_competencia_municipal_base'] = tot.codigo_ibge.map(mun)
tot['status'] = 'provisório'; tot['fonte'] = 'macc_sintetica_v2.py'
gravar(tot, S / 'macc_v2_totais_por_municipio.csv')
ra = tot.groupby('arquetipo').agg(municipios=('codigo_ibge', 'size'), populacao=('populacao', 'sum'), potencial_base_t=('potencial_base', 'sum'), potencial_teto_t=('potencial_teto', 'sum'),
        potencial_teto_liquido_t=('potencial_teto_liquido', 'sum'), custo_base=('custo_base', 'sum'), mediana_t_por_mil_hab_base=('t_por_mil_hab_base', 'median'),
        mediana_t_por_mil_hab_teto=('t_por_mil_hab_teto', 'median'), mediana_pct_comp_municipal=('pct_competencia_municipal_base', 'median')).reset_index()
ra['mac_medio_ponderado_base'] = ra.custo_base / ra.potencial_base_t
ra['status'] = 'provisório'
gravar(ra, S / 'macc_v2_resumo_por_arquetipo.csv')
am = r.groupby(['arquetipo', 'id_medida', 'medida', 'setor']).agg(potencial_base_t=('potencial_base', 'sum'), potencial_teto_t=('potencial_teto', 'sum'),
        municipios_com_potencial=('potencial_base', lambda s: int((s > 0).sum())), mac_r_tco2e=('mac_r_tco2e', 'first')).reset_index()
am['status'] = 'provisório'
gravar(am, S / 'macc_v2_arquetipo_medida.csv')

nm = r.groupby(['id_medida', 'medida', 'setor']).agg(
    potencial_base_Mt=('potencial_base', lambda s: s.sum() / 1e6), potencial_teto_Mt=('potencial_teto', lambda s: s.sum() / 1e6),
    potencial_teto_liquido_Mt=('potencial_teto_liquido_sobreposicoes', lambda s: s.sum() / 1e6),
    bruto_base_Mt=('potencial_base_bruto', lambda s: s.sum() / 1e6), bruto_teto_Mt=('potencial_teto_bruto', lambda s: s.sum() / 1e6),
    municipios_com_potencial=('potencial_base', lambda s: int((s > 0).sum())), municipios_sem_indicador=('potencial_base', lambda s: int(s.isna().sum())),
    mun_limitados_teto_medida_base=('limitado_medida_base', 'sum'), mun_limitados_teto_medida_teto=('limitado_medida_teto', 'sum'),
    mun_limitados_teto_subsetor_base=('limitado_subsetor_base', 'sum'), mun_limitados_teto_subsetor_teto=('limitado_subsetor_teto', 'sum')).reset_index()
nm['calculavel_fora_do_rio'] = nm.id_medida.map(B.calculavel)
nm['status'] = nm.id_medida.map(B.status)
gravar(nm, S / 'macc_v2_nacional_por_medida.csv')
ns = nm.groupby('setor')[['potencial_base_Mt', 'potencial_teto_Mt', 'potencial_teto_liquido_Mt', 'bruto_base_Mt', 'bruto_teto_Mt']].sum().reset_index()
ns.loc[len(ns)] = ['TOTAL'] + ns.iloc[:, 1:].sum().tolist()
ns['status'] = 'provisório (inclui o Rio com as quantidades do relatório nas medidas pendentes e no esgoto)'
gravar(ns, S / 'macc_v2_nacional_por_setor.csv')

# municípios limitados (qualquer medida)
lim = []
for v in ('base', 'teto'):
    for col, g in r[r.coluna_teto_seeg != ''].groupby('coluna_teto_seeg'):
        q = g.groupby('codigo_ibge').agg(m=(f'limitado_medida_{v}', 'max'), s=(f'limitado_subsetor_{v}', 'max'), bruto=(f'potencial_{v}_bruto', 'sum'), final=(f'potencial_{v}', 'sum'), teto=('teto_seeg_t', 'first'))
        lim.append(dict(referencia=v, subsetor_seeg=NOME_TETO[col], municipios_com_teto_valido=int(q.teto.notna().sum()), municipios_com_teto_estimado=SEM_TETO_SEEG[col],
                        limitados_por_medida=int(q.m.sum()), limitados_pela_soma_do_subsetor=int(q.s.sum()), limitados_total=int(((q.m + q.s) > 0).sum()),
                        corte_Mt=(q.bruto.sum() - q.final.sum()) / 1e6, potencial_sem_teto_valido_Mt=q[q.teto.isna()].final.sum() / 1e6))
lim = pd.DataFrame(lim); gravar(lim, S / 'tetos_seeg_municipios_limitados.csv')

# ---------------------------------------------------------------- checagem de cima para baixo (SEEG 14, nacional)
chk_n = ler(R / '01_dados/processados/seeg_checagem_nacional.csv'); ANO = int(base.ano_seeg.iloc[0])
nac = chk_n[chk_n.ano == ANO].set_index('grupo')
GR = [('Esgotamento (id 20)', [20], 'emis_res_efluentes_domesticos', 'Efluentes líquidos domésticos'),
      ('Resíduos (ids 18 e 19)', [18, 19], 'emis_res_disposicao_final', 'Disposição final de resíduos sólidos'),
      ('Lixo Zero (id 18)', [18], 'emis_res_disposicao_final', 'Disposição final de resíduos sólidos'),
      ('Transportes (ids 1 a 12)', list(range(1, 13)), 'emis_transportes', 'Transportes'),
      ('Transportes de passageiros (ids 1-7, 9-12)', [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12], 'emis_transp_passageiros', 'Transportes de passageiros'),
      ('Transporte de carga (id 8)', [8], 'emis_transp_carga', 'Transporte de carga')]
chk = []
for nome, ids, g, sub in GR:
    s = r[r.id_medida.isin(ids)]
    for v in ('base', 'teto'):
        p = s[f'potencial_{v}'].sum() / 1e6; e = nac.nacional_t[g] / 1e6; em = nac.soma_municipios_t[g] / 1e6
        chk.append(dict(grupo=nome, referencia=v, potencial_nacional_Mt=p, subsetor_SEEG=sub, ano_SEEG=ANO, emissoes_SEEG_nacional_Mt=e, emissoes_SEEG_soma_municipios_Mt=em,
                        potencial_sobre_emissoes=p / e, situacao='INCONSISTENTE: potencial maior que as emissões' if p > e else 'ok (abaixo das emissões do subsetor)'))
for i in sorted(TETO):                                           # critério de aceite 2: por medida
    s = r[r.id_medida == i]; g = {PASS: 'emis_transp_passageiros', CARGA: 'emis_transp_carga', DISP: 'emis_res_disposicao_final', EFL: 'emis_res_efluentes_domesticos'}[TETO[i]]
    for v in ('base', 'teto'):
        p = s[f'potencial_{v}'].sum() / 1e6; e = nac.nacional_t[g] / 1e6
        chk.append(dict(grupo=f'medida {i} — {B.medida[i]}', referencia=v, potencial_nacional_Mt=p, subsetor_SEEG=NOME_TETO[TETO[i]], ano_SEEG=ANO, emissoes_SEEG_nacional_Mt=e,
                        emissoes_SEEG_soma_municipios_Mt=nac.soma_municipios_t[g] / 1e6, potencial_sobre_emissoes=p / e,
                        situacao='INCONSISTENTE: potencial maior que as emissões' if p > e else 'ok (abaixo das emissões do subsetor)'))
chk = pd.DataFrame(chk); chk['status'] = 'provisório'; chk['fonte'] = 'SEEG 14 (seeg_checagem_nacional.csv); macc_sintetica_v2.py'; gravar(chk, S / 'checagem_top_down_SEEG14_v2.csv')

# ---------------------------------------------------------------- reprodução do Rio (critério de aceite 1)
rr = r[r.codigo_ibge == RIO].set_index('id_medida')
rep = pd.DataFrame({'id': bib.id, 'medida': bib.medida, 'calculavel_fora_do_rio': bib.calculavel, 'tabela2_base_t': bib.abat_base_tabela2_t.to_numpy(), 'modelo_base_t': rr.potencial_base.reindex(bib.id).to_numpy(),
                    'tabela4_teto_t': bib.abat_scaleup_tabela4_t.to_numpy(), 'modelo_teto_t': rr.potencial_teto.reindex(bib.id).to_numpy()})
rep['desvio_base_pct'] = 100 * (rep.modelo_base_t / rep.tabela2_base_t - 1); rep['desvio_teto_pct'] = 100 * (rep.modelo_teto_t / rep.tabela4_teto_t - 1)
rep['dentro_de_1pct'] = (rep.desvio_base_pct.abs() <= 1) & (rep.desvio_teto_pct.abs() <= 1)
rep['status'] = 'provisório'; rep['fonte'] = 'Relatório MACC Rio 2030, Tabelas 2 e 4; macc_sintetica_v2.py'
rep['como_o_rio_e_calculado'] = np.where(bib.id == 20, 'regra geral: estoque do Censo 2022 (decisão do autor); NÃO reproduz a Tabela 2 — ver esgoto_rio_dois_valores.csv',
                                 np.where(bib.calculavel == 1, 'estoque do Rio × coeficiente calibrado no Rio', 'quantidade do relatório (medida pendente fora do Rio)'))
gravar(rep, S / 'reproducao_rio_v2.csv')
e20 = rr.loc[20]
esg = pd.DataFrame([
    dict(valor='Tabela 2 / Tabela 4 (quantidade do relatório: 1.500.000 e 2.161.506 hab)', base_t=B.abat_base_tabela2_t[20], teto_t=B.abat_scaleup_tabela4_t[20], habitantes_base=1500000, habitantes_teto=2161506,
         fonte='Relatório MACC Rio 2030, Tabelas 2 e 4, Ficha 14', status='não usado no modelo (quantidade sem lastro no Censo do Rio)'),
    dict(valor='Estoque do Censo 2022: população em solução precária (fossa rudimentar, vala, rio/lago/mar, outra, sem banheiro)', base_t=e20.potencial_base_estoque_censo, teto_t=e20.potencial_teto_estoque_censo,
         habitantes_base=rio.pop_esgoto_precario * B.coef_base[20], habitantes_teto=rio.pop_esgoto_precario, fonte='SIDRA 6805 × fator 0,1422 t/hab·ano da Ficha 14', status='ADOTADO no modelo (decisão do autor, dez/2026); provisório (população = população × % de domicílios)'),
    dict(valor='Limite superior: população sem rede (inclui fossa séptica)', base_t=e20.potencial_base_sem_rede_limite_superior, teto_t=e20.potencial_teto_sem_rede_limite_superior,
         habitantes_base=rio.pop_sem_rede_esgoto * B.coef_base[20], habitantes_teto=rio.pop_sem_rede_esgoto, fonte='SIDRA 6805 × fator 0,1422 t/hab·ano', status='provisório — limite superior')])
esg['decisao'] = 'autor optou pelo estoque do Censo (dez/2026); a Ficha 14 do relatório do Rio deve ser revista'
gravar(esg, S / 'esgoto_rio_dois_valores.csv')

pd.set_option('display.width', 260); pd.set_option('display.max_columns', 40); pd.set_option('display.max_colwidth', 60)
print('== Nacional por medida (Mt) =='); print(nm.drop(columns=['status', 'setor']).round(3).to_string(index=False))
print('== Nacional por setor (Mt) =='); print(ns.drop(columns='status').round(3).to_string(index=False))
alt = r[r.id_medida == 20]
print('Esgoto nacional (Mt) — principal: base %.3f, teto %.3f | Rio pelo Censo: base %.3f, teto %.3f | limite superior sem rede: base %.3f, teto %.3f' % (
    alt.potencial_base.sum() / 1e6, alt.potencial_teto.sum() / 1e6, alt.potencial_base_estoque_censo.sum() / 1e6, alt.potencial_teto_estoque_censo.sum() / 1e6,
    alt.potencial_base_sem_rede_limite_superior.sum() / 1e6, alt.potencial_teto_sem_rede_limite_superior.sum() / 1e6))
print('== Tetos SEEG =='); print(lim.round(3).to_string(index=False))
print('== Checagem de cima para baixo =='); print(chk.round(3).to_string(index=False))
print('== Rio =='); print(rep.round(3).to_string(index=False)); print(esg.round(0).to_string(index=False))
print('== Arquétipos =='); print(ra.round(2).to_string(index=False))
print('Medidas calculáveis fora do Rio:', int(bib.calculavel.sum()), '| pendentes:', int((bib.calculavel == 0).sum()))

# ---------------------------------------------------------------- validação externa e comparação v1 x v2
if '--sem-validacao' not in sys.argv:
    val = R / '04_validacao/validacao.py'
    for rot, arq_ in (('v2', V2 / 'macc_sintetica_v2_municipios.csv'), ('v2_teto', S / 'macc_sintetica_v2_municipios_teto_para_validacao.csv')):
        out = subprocess.run([sys.executable, str(val), '--modelo', str(arq_), '--rotulo', rot], capture_output=True, text=True)
        (S / f'validacao_{rot}_terminal.txt').write_text(out.stdout + out.stderr, encoding='utf-8')
        print(f'validacao.py --rotulo {rot}: código {out.returncode}; ', out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr[-400:])
    sv = R / '04_validacao/saidas'
    K = ['codigo_ibge', 'municipio', 'setor', 'ano_inventario']
    c = {k: ler(sv / f'comparacao_{k}.csv') for k in ('v1', 'v2', 'v2_teto')}
    j = c['v1'][c['v1'].inventario_de_referencia == 1][K + ['papel', 'emissoes_inventario_t', 'potencial_plano_reducao_t', 'ano_alvo_plano']]
    for k in c:
        x = c[k][K + ['potencial_sintetico_t', 'razao_sintetico_emissoes', 'checagem_razao', 'erro_relativo_vs_plano', 'tau_kendall_setores', 'tau_kendall_medidas', 'n_pares_tau', 'medidas_modelo_sem_potencial']]
        j = j.merge(x.rename(columns={q: f'{q}_{k}' for q in x.columns if q not in K}), on=K, how='left')
    j['status'] = 'provisório (ver ressalvas do RELATORIO_VALIDACAO.md)'
    gravar(j, S / 'comparacao_v1_v2_controles.csv')
    p = {k: ler(sv / f'comparacao_{k}_pares.csv') for k in c}
    KP = ['codigo_ibge', 'municipio', 'grupo', 'ids_medida_modelo', 'potencial_plano_t']
    jp = p['v1'][KP + ['qualidade_correspondencia']]
    for k in p:
        jp = jp.merge(p[k][KP + ['potencial_sintetico_t', 'razao_sintetico_plano']].rename(columns={'potencial_sintetico_t': f'sintetico_t_{k}', 'razao_sintetico_plano': f'razao_{k}'}), on=KP, how='left')
    gravar(jp, S / 'comparacao_v1_v2_pares.csv')
    cols = ['municipio', 'setor', 'emissoes_inventario_t'] + [f'razao_sintetico_emissoes_{k}' for k in c] + ['potencial_plano_reducao_t'] + [f'erro_relativo_vs_plano_{k}' for k in c]
    print('== Controles: v1 x v2 (base) x v2 (teto) =='); print(j[cols].round(3).to_string(index=False))
    print(j.groupby('municipio')[[f'tau_kendall_medidas_{k}' for k in c] + [f'tau_kendall_setores_{k}' for k in c] + [f'medidas_modelo_sem_potencial_{k}' for k in c]].first().round(3).to_string())
    print(jp.round(3).to_string(index=False))
    print('Linhas com potencial >= emissões (inventário de referência):', {k: int(j[f'checagem_razao_{k}'].astype(str).str.startswith('INCONS').sum()) for k in c})
