"""v2 - base municipal integrada (5.570 municípios do Censo 2022).

Junta: Censo 2022 + PIB 2021 (SIDRA, agente DADOS), extras (VAB industrial 2021), SEEG 14 Municípios (2025, GWP-AR5),
frota SENATRAN (out/2026), REGIC 2018, tipo de esgotamento do Censo (lido do JSON bruto do SIDRA, tabela 6805),
coordenadas (kelvins/municipios-brasileiros) e, só para registro, o emprego industrial do Atlas 2010 usado no v1.
Nada é estimado aqui, exceto os tratamentos documentados nas colunas *_tratado / teto_* (ver dicionário ao final).
Saídas: base_municipal_v2.csv e base_municipal_v2_dicionario.csv (nesta pasta).
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]
P = R / '01_dados/processados'
B = R / '01_dados/brutos'
V2 = Path(__file__).resolve().parent
ler = lambda f: pd.read_csv(f, encoding='utf-8-sig')

censo = ler(P / 'censo_pib_oficial.csv')
extras = ler(P / 'censo_pib_oficial_extras.csv')
seeg = ler(P / 'seeg_municipios.csv')
frota = ler(P / 'frota_municipios.csv')
regic = ler(P / 'regic_municipios.csv')
assert seeg.ano.nunique() == 1 and seeg.ano.iloc[0] == seeg.ano.max()     # arquivo traz só o ano mais recente (2025)
ANO_SEEG = int(seeg.ano.iloc[0])

# ---- tipo de esgotamento sanitário (Censo 2022, SIDRA 6805, domicílios) direto do JSON bruto ----
J = json.load(open(B / 'novos/sidra_censo2022_pib_municipios.json', encoding='utf-8'))
linhas = {}
for res in J['tabelas']['6805']['dados'][0]['resultados']:
    cat = list(res['classificacoes'][0]['categoria'].keys())[0]
    for s in res['series']:
        v = s['serie']['2022']
        linhas.setdefault(int(s['localidade']['id']), {})[cat] = 0.0 if v == '-' else pd.to_numeric(v, errors='coerce')
esg = pd.DataFrame.from_dict(linhas, orient='index').rename_axis('codigo_ibge').reset_index()
CAT = {'46292': 'dom_total', '46290': 'dom_rede', '72112': 'dom_fossa_septica_nao_ligada', '72113': 'dom_fossa_rudimentar',
       '92858': 'dom_vala', '72114': 'dom_rio_lago_mar', '72115': 'dom_outra_forma', '92861': 'dom_sem_banheiro'}
esg = esg.rename(columns=CAT)[['codigo_ibge'] + list(CAT.values())]
PREC = ['dom_fossa_rudimentar', 'dom_vala', 'dom_rio_lago_mar', 'dom_outra_forma', 'dom_sem_banheiro']
esg['pct_esgoto_precario'] = 100 * esg[PREC].sum(axis=1, min_count=len(PREC)) / esg.dom_total
esg['pct_esgoto_fossa_septica'] = 100 * esg.dom_fossa_septica_nao_ligada / esg.dom_total

# ---- coordenadas e capital ----
mun = ler(B / 'municipios_kelvins.csv')[['codigo_ibge', 'latitude', 'longitude', 'capital']]
# ---- emprego industrial 2010 (v1), só para comparação ----
v1 = ler(P / 'base_municipal_preliminar.csv')[['codigo_ibge', 'pct_emp_industria_2010']]

b = censo.merge(extras, on='codigo_ibge', how='left', validate='1:1')
b = b.merge(mun, on='codigo_ibge', how='left', validate='1:1')
b = b.merge(esg[['codigo_ibge', 'dom_total', 'pct_esgoto_precario', 'pct_esgoto_fossa_septica']], on='codigo_ibge', how='left', validate='1:1')
b = b.merge(seeg.drop(columns='ano'), on='codigo_ibge', how='left', validate='1:1')
b = b.merge(frota.rename(columns={'total': 'frota_total', 'ano_mes': 'frota_ano_mes'}), on='codigo_ibge', how='left', validate='1:1')
b = b.merge(regic.rename(columns={'status': 'regic_status'}), on='codigo_ibge', how='left', validate='1:1')
b = b.merge(v1, on='codigo_ibge', how='left', validate='1:1')
b = b.rename(columns={'municipio': 'nome'})
b['capital'] = b.capital.fillna(0).astype(int)
b['ano_seeg'] = ANO_SEEG
assert len(b) == 5570 and b.codigo_ibge.is_unique

# ---- estoques derivados (mesmas contas da planilha e da aplicação web) ----
b['log_populacao'] = np.log10(b.populacao)
b['pop_urbana'] = b.populacao * b.pct_pop_urbana / 100
b['pop_com_coleta'] = b.populacao * b.pct_lixo_coletado / 100
b['pop_sem_rede_esgoto'] = b.populacao * (1 - b.pct_esgoto_rede / 100)        # limite superior (inclui fossa séptica)
b['pop_esgoto_precario'] = b.populacao * b.pct_esgoto_precario / 100          # fossa rudimentar, vala, rio/lago/mar, outra, sem banheiro
# REGIC em 5 classes (1º nível da hierarquia): 5 metrópole ... 1 centro local
b['regic_classe'] = pd.cut(b.nivel_ordem, [0, 3, 6, 8, 10, 11], labels=[5, 4, 3, 2, 1]).astype(float)

# ---- SEEG: tratamento dos valores não utilizáveis como teto ----
# Disposição final <= 0 (27 municípios; 24 deles com emis_residuos < 0): provável crédito de recuperação de metano em
# municípios-sede de aterro (hipótese do agente DADOS, NÃO confirmada). O dado não é usado como teto nem como perfil.
b['seeg_disposicao_confiavel'] = (b.emis_res_disposicao_final > 0).astype(int)
b['teto_seeg_transp_passageiros'] = b.emis_transp_passageiros.where(b.emis_transp_passageiros > 0)
b['teto_seeg_transp_carga'] = b.emis_transp_carga.where(b.emis_transp_carga > 0)
b['teto_seeg_disposicao_final'] = b.emis_res_disposicao_final.where(b.emis_res_disposicao_final > 0)
b['teto_seeg_efluentes_domesticos'] = b.emis_res_efluentes_domesticos.where(b.emis_res_efluentes_domesticos > 0)

# ---- variáveis per capita para os arquétipos ----
pop = b.populacao
b['emis_pc_transportes'] = b.emis_transportes / pop
b['emis_pc_energia_exc_transportes'] = (b.emis_energia - b.emis_transportes).clip(lower=0) / pop     # energia SEM transportes
# resíduos: efluentes + disposição; onde a disposição não é confiável, a parcela é imputada pela mediana per capita da UF
disp_pc = (b.emis_res_disposicao_final / pop).where(b.seeg_disposicao_confiavel == 1)
b['emis_pc_disposicao_tratada'] = disp_pc.fillna(disp_pc.groupby(b.uf).transform('median'))
b['emis_pc_residuos_tratado'] = b.emis_res_efluentes_domesticos / pop + b.emis_pc_disposicao_tratada
b['emis_pc_agro'] = b.emis_agro / pop
b['emis_pc_mut'] = b.emis_mut / pop
b['auto_por_mil_hab'] = 1000 * b.automoveis / pop
b['moto_por_mil_hab'] = 1000 * (b.motocicletas + b.motonetas) / pop
b['onibus_por_mil_hab'] = 1000 * (b.onibus + b.micro_onibus) / pop
b['caminhao_por_mil_hab'] = 1000 * (b.caminhoes + b.caminhoes_trator) / pop

b['status_dados'] = np.where(b.seeg_disposicao_confiavel == 0, 'SEEG disposição final <= 0: sem teto municipal de resíduos; perfil imputado (mediana da UF)', 'completo')
b = b.sort_values('codigo_ibge').reset_index(drop=True)
b.to_csv(V2 / 'base_municipal_v2.csv', index=False, encoding='utf-8-sig')

F = {'censo': 'IBGE, Censo 2022 e PIB dos Municípios 2021 via SIDRA (01_dados/processados/censo_pib_oficial.csv)',
     'extras': 'IBGE, SIDRA 5938/6803 (censo_pib_oficial_extras.csv)',
     'esg': 'IBGE, Censo 2022, SIDRA 6805 (JSON bruto em 01_dados/brutos/novos; derivado neste script)',
     'seeg': f'SEEG 14.0 Municípios, {ANO_SEEG}, tCO2e GWP-AR5, só emissões brutas (seeg_municipios.csv)',
     'frota': 'SENATRAN, frota registrada por município e tipo, out/2026 (frota_municipios.csv)',
     'regic': 'IBGE, REGIC 2018, cópia do Wayback Machine (regic_municipios.csv)',
     'kel': 'kelvins/municipios-brasileiros (GitHub)', 'atlas': 'Atlas Brasil 2010 via abjData (base do v1; não usado no v2)',
     'der': 'derivada neste script'}
def fonte(c):
    if c in ('latitude', 'longitude', 'capital'): return F['kel'], 'ok'
    if c in extras.columns: return F['extras'], 'ok'
    if c in censo.columns or c == 'nome': return F['censo'], 'ok'
    if c in ('dom_total', 'pct_esgoto_precario', 'pct_esgoto_fossa_septica'): return F['esg'], 'ok'
    if c in seeg.columns: return F['seeg'], 'ok (valores negativos em disposição final mantidos como vieram)'
    if c in frota.columns or c in ('frota_total', 'frota_ano_mes'): return F['frota'], 'ok (frota registrada, não circulante)'
    if c in regic.columns or c == 'regic_status': return F['regic'], 'ok (conferir com o arquivo oficial do IBGE)'
    if c == 'pct_emp_industria_2010': return F['atlas'], 'só para comparação'
    if c == 'pop_esgoto_precario': return F['der'] + ': populacao × % de DOMICÍLIOS em solução precária', 'provisório (supõe o mesmo nº de moradores por domicílio)'
    if c == 'pop_sem_rede_esgoto': return F['der'] + ': populacao × (1 − pct_esgoto_rede/100)', 'provisório (limite superior: inclui fossa séptica)'
    if c in ('emis_pc_disposicao_tratada', 'emis_pc_residuos_tratado'): return F['der'] + '; disposição <= 0 imputada pela mediana per capita da UF', 'provisório (tratamento de 27 municípios)'
    if c.startswith('teto_seeg'): return F['der'] + ': emissão SEEG do subsetor, vazio quando <= 0', 'provisório (teto só onde o dado é positivo)'
    return F['der'], 'ok'
pd.DataFrame([dict(coluna=c, fonte=fonte(c)[0], status=fonte(c)[1]) for c in b.columns]).to_csv(V2 / 'base_municipal_v2_dicionario.csv', index=False, encoding='utf-8-sig')

print(b.shape, '| nulos:', b.isna().sum()[b.isna().sum() > 0].to_dict())
print('SEEG disposição não confiável:', int((b.seeg_disposicao_confiavel == 0).sum()), '| resíduos < 0:', int((b.emis_residuos < 0).sum()))
print('Brasil: pop', int(b.populacao.sum()), '| sem rede', int(b.pop_sem_rede_esgoto.sum()), '| precário', int(b.pop_esgoto_precario.sum()))
print(b[b.codigo_ibge == 3304557][['populacao', 'pop_urbana', 'pop_com_coleta', 'pop_sem_rede_esgoto', 'pop_esgoto_precario', 'onibus', 'automoveis', 'caminhoes', 'regic_classe']].T)
