"""v2 - gera a planilha Modelo_MACC_sintetica_v2.xlsx e os dados da aplicação web (app_web_v2/*.json).

A planilha refaz, com fórmulas vivas (INDEX/MATCH), a mesma conta de 03_modelagem/v2/macc_sintetica_v2.py.
Depois de gerar: python <skill xlsx>/scripts/recalc.py 06_ferramenta/Modelo_MACC_sintetica_v2.xlsx 180
O index.html da aplicação é mantido à mão em app_web_v2/ (este script só grava os .json).
"""
from pathlib import Path
import json
import shutil
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.datavalidation import DataValidation
import sys

F6 = Path(__file__).resolve().parent
R = F6.parent; V2 = R / '03_modelagem/v2'
ler = lambda f: pd.read_csv(f, encoding='utf-8-sig')
base = ler(V2 / 'base_municipal_v2.csv').merge(ler(V2 / 'arquetipos_v2.csv')[['codigo_ibge', 'arquetipo', 'nome_arquetipo']], on='codigo_ibge')
bib = ler(V2 / 'biblioteca_v2.csv'); ele = ler(V2 / 'elegibilidade_v2.csv'); mapa = ler(V2 / 'mapeamento_elegibilidade_v1_v2.csv')
perf = ler(V2 / 'saidas/perfil_arquetipos_v2.csv'); ARQ = sorted(perf.arquetipo)
sys.path.insert(0, str(V2)); from regras_v2 import preencher_tetos, POP_MIN
base = preencher_tetos(base)      # teto substituto onde o SEEG municipal não é positivo (provisório)
base = base.sort_values(['uf', 'nome']).reset_index(drop=True)
RIO = 3304557; N = len(base); ULT = N + 1
SEM = 'sem teto'                      # texto gravado onde o SEEG não dá teto válido (<= 0)
SEM_COL = 'sem teto municipal'

# =====================================================================  PLANILHA
A = 'Arial'; NAVY = '1B365D'
HF = Font(name=A, bold=True, color='FFFFFF', size=10); HFILL = PatternFill('solid', fgColor=NAVY)
NF = Font(name=A, size=10); BF = Font(name=A, size=10, bold=True); BLUE = Font(name=A, size=10, color='0000FF'); GREEN = Font(name=A, size=10, color='008000')
IT = Font(name=A, size=9, italic=True); YEL = PatternFill('solid', fgColor='FFFF00'); GRAY = PatternFill('solid', fgColor='F2F2F2')
WR = Alignment(wrap_text=True, vertical='top')
def header(ws, row, cols, widths):
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(row, i, c); x.font = HF; x.fill = HFILL; x.alignment = Alignment(wrap_text=True, vertical='center'); ws.column_dimensions[CL(i)].width = w

wb = Workbook(); ws = wb.active; ws.title = 'Leia-me'
ws['A1'] = 'Modelo de MACC sintética por município — v2 (provisório)'; ws['A1'].font = Font(name=A, bold=True, size=13, color=NAVY)
LM = ['Protótipo da Etapa 3 da tese. Não usar como resultado: indicadores de estoque são proxies, a elegibilidade por arquétipo é herdada do v1 e o MAC é o do Rio.', '',
      'Como usar:',
      '1. Na aba Calculadora, digite o código IBGE do município na célula amarela C3 (ex.: 3304557 Rio de Janeiro; 3550308 São Paulo; 1500602 Altamira; 5107925 Sorriso).',
      '2. A calculadora mostra o arquétipo v2, a elegibilidade, o estoque local de cada medida, a quantidade física e o potencial em duas referências: escala base e teto do Scale-Up.',
      '3. Valores em azul são entradas e podem ser trocados (abas Biblioteca, Elegibilidade e Base_municipal). O resto é fórmula.', '',
      'Lógica (igual a 03_modelagem/v2/macc_sintetica_v2.py):',
      '   quantidade = estoque local × coeficiente;  coeficiente = quantidade do Rio ÷ estoque do Rio (calibrado no Rio; aba Biblioteca)',
      '   potencial bruto = abatimento unitário × quantidade × elegibilidade do arquétipo (S e C contam; N zera)',
      '   teto 1: o potencial de cada medida não passa das emissões do subsetor correspondente no SEEG 14 (2025) do município, quando o dado é positivo',
      '   teto 2: a soma das medidas do mesmo subsetor também não passa dessas emissões. Na base, redução proporcional; no teto do Scale-Up, parte-se da base e distribui-se a folga restante em proporção ao acréscimo de cada medida (o teto nunca fica abaixo da base).',
      '   porte mínimo: BRT, e-BRT, VLT e VLP só acima de 500 mil habitantes; BRS, hubs de caminhões elétricos e bicicletas compartilhadas só acima de 100 mil (limiares provisórios, aba Biblioteca, coluna W).',
      'Duas referências: potencial_base usa a escala base do Rio (Tabela 2 do Relatório MACC Rio 2030) e é a coluna de referência; potencial_teto usa o teto do Scale-Up (Tabela 4).', '',
      'Exceções e pendências:',
      '• Dez medidas não têm indicador nacional (BRT Euro VI, e-BRT, ônibus escolar, VLT, VLP, data centers, shore power, Purga Zero, Morar Carioca, reflorestamento): só o Rio tem valor, com a quantidade do relatório.',
      '• Esgotamento (medida 20): o estoque é a população em solução precária do Censo 2022 (fossa rudimentar, vala, rio/lago/mar, outra forma, sem banheiro), inclusive no Rio (decisão do autor, dez/2026). Por isso o Rio dá cerca de 24,5 mil t na base, e não os 213.305 t da Tabela 2, cuja quantidade (1,5 milhão de habitantes) não tem lastro no Censo.',
      '• Resíduos (18 e 19): RSU coletado estimado com o per capita do Rio (1,46 kg/hab·dia) para todos os municípios — provisório.',
      '• Onde o SEEG municipal não traz emissão positiva do subsetor (27 municípios em disposição final, prováveis sedes de aterro; 45 em transportes), o teto é estimado pela mediana per capita do arquétipo × população (provisório).',
      '• O potencial não desconta as sobreposições entre medidas (ver README, seção v2).', '',
      'Cores: amarelo = escolha do município; azul = entrada; verde = vínculo com outra aba; preto = fórmula.',
      'Fontes: Censo 2022 e PIB 2021 (SIDRA/IBGE); SEEG 14 Municípios, 2025, GWP-AR5; SENATRAN, frota de out/2026; REGIC 2018; Relatório Final MACC Rio 2030 (Centro Clima/COPPE/UFRJ, out/2026), Tabelas 2 e 4 e fichas do Anexo III.']
for i, t in enumerate(LM, 3): ws.cell(i, 1, t).font = NF
ws.column_dimensions['A'].width = 170

# ---- Base_municipal
wsb = wb.create_sheet('Base_municipal')
BC = ['codigo_ibge', 'nome', 'uf', 'arquetipo', 'nome_arquetipo', 'populacao', 'pct_pop_urbana', 'pct_lixo_coletado', 'pct_esgoto_precario', 'pct_esgoto_rede',
      'onibus', 'automoveis', 'caminhoes', 'teto_seeg_transp_passageiros', 'teto_seeg_transp_carga', 'teto_seeg_disposicao_final', 'teto_seeg_efluentes_domesticos',
      'pop_urbana', 'pop_com_coleta', 'rsu_coletado_t_ano', 'pop_esgoto_precario', 'pop_sem_rede_esgoto']
header(wsb, 1, BC, [12, 28, 5, 9, 40, 12, 10, 10, 10, 10, 10, 11, 10, 14, 14, 14, 14, 13, 13, 14, 14, 14])
PARAM_RSU = 'Biblioteca!$C$27'
for r, m in enumerate(base.itertuples(index=False), 2):
    for c, v in enumerate([m.codigo_ibge, m.nome, m.uf, m.arquetipo, m.nome_arquetipo], 1): wsb.cell(r, c, v).font = NF
    for c, v, f in [(6, m.populacao, '#,##0'), (7, m.pct_pop_urbana, '0.00'), (8, m.pct_lixo_coletado, '0.00'), (9, m.pct_esgoto_precario, '0.00'), (10, m.pct_esgoto_rede, '0.00'),
                    (11, m.onibus, '#,##0'), (12, m.automoveis, '#,##0'), (13, m.caminhoes, '#,##0')]:
        x = wsb.cell(r, c, float(v)); x.font = BLUE; x.number_format = f
    for c, v in [(14, m.teto_seeg_transp_passageiros), (15, m.teto_seeg_transp_carga), (16, m.teto_seeg_disposicao_final), (17, m.teto_seeg_efluentes_domesticos)]:
        x = wsb.cell(r, c, SEM if pd.isna(v) else float(v)); x.font = BLUE; x.number_format = '#,##0'
    for c, f in [(18, f'=F{r}*G{r}/100'), (19, f'=F{r}*H{r}/100'), (20, f'=S{r}*{PARAM_RSU}'), (21, f'=F{r}*I{r}/100'), (22, f'=F{r}*(1-J{r}/100)')]:
        x = wsb.cell(r, c, f); x.font = NF; x.number_format = '#,##0'
wsb.freeze_panes = 'C2'; wsb.auto_filter.ref = f'A1:V{ULT}'
BASE_RNG = f'Base_municipal!$A$2:$V${ULT}'; BASE_COD = f'Base_municipal!$A$2:$A${ULT}'; BASE_HDR = 'Base_municipal!$A$1:$V$1'

# ---- Elegibilidade
wse = wb.create_sheet('Elegibilidade'); header(wse, 1, ['ID', 'Medida'] + ARQ, [5, 60] + [7] * len(ARQ))
for r, m in enumerate(ele.itertuples(index=False), 2):
    wse.cell(r, 1, m.id).font = NF; wse.cell(r, 2, m.medida).font = NF
    for c, a in enumerate(ARQ, 3):
        v = getattr(m, a); x = wse.cell(r, c, v); x.font = BLUE; x.alignment = Alignment(horizontal='center'); x.fill = PatternFill('solid', fgColor={'S': 'D5F5E3', 'C': 'FCF3CF', 'N': 'F2F2F2'}[v])
wse.cell(25, 1, 'S = elegível; C = condicional (consórcio ou avaliação caso a caso; entra no cálculo); N = não elegível. PROVISÓRIO: cada arquétipo v2 herda as regras do arquétipo v1 predominante (tabela abaixo).').font = IT
header_r = 27
for c, t in enumerate(['Arquétipo v2', 'Nome', 'Regras herdadas do v1', '% dos municípios vindos desse v1', 'Status'], 1):
    x = wse.cell(header_r, c, t); x.font = HF; x.fill = HFILL
for r, m in enumerate(mapa.itertuples(index=False), header_r + 1):
    for c, v in enumerate([m.arquetipo_v2, m.nome_arquetipo_v2, m.regras_herdadas_do_v1, m.pct_municipios_vindos_desse_v1, m.status], 1): wse.cell(r, c, v).font = NF
dv = DataValidation(type='list', formula1='"S,C,N"'); wse.add_data_validation(dv); dv.add(f'C2:{CL(2 + len(ARQ))}23')
ELE_RNG = f'Elegibilidade!$C$2:${CL(2 + len(ARQ))}$23'; ELE_HDR = f'Elegibilidade!$C$1:${CL(2 + len(ARQ))}$1'

# ---- Biblioteca
wsl = wb.create_sheet('Biblioteca')
LC = ['ID', 'Medida', 'Setor', 'Unidade física', 'Indicador de estoque local (coluna da Base_municipal)', 'Quantidade no Rio — escala base', 'Quantidade no Rio — teto do Scale-Up',
      'Abatimento unitário (tCO₂e/unidade·ano)', 'MAC no Rio (R$/tCO₂e)', 'Estoque do Rio', 'Coeficiente base (unidades por unidade de estoque)', 'Coeficiente teto',
      'Quantidade fixa no Rio — base (exceção)', 'Quantidade fixa no Rio — teto (exceção)', 'Coluna do teto SEEG', 'Competência', 'Status', 'Fonte',
      'Tabela 2 — potencial base no Rio (t)', 'Tabela 4 — potencial no teto no Rio (t)', 'Confere base (modelo ÷ Tabela 2)', 'Confere teto (modelo ÷ Tabela 4)', 'População mínima para elegibilidade (porte, provisório)']
header(wsl, 1, LC, [5, 52, 20, 24, 24, 14, 14, 14, 12, 14, 16, 14, 14, 14, 30, 34, 50, 44, 14, 14, 12, 12, 16])
for r, m in enumerate(bib.itertuples(index=False), 2):
    for c, v in [(1, m.id), (2, m.medida), (3, m.setor), (4, m.unidade_fisica), (16, m.competencia), (17, m.status), (18, m.fonte)]:
        x = wsl.cell(r, c, v); x.font = NF; x.alignment = WR
    x = wsl.cell(r, 5, m.indicador_estoque_local); x.font = BLUE
    for c, v, f in [(6, m.qtd_base_rio, '#,##0.00'), (7, m.qtd_teto_rio, '#,##0.00'), (8, m.abatimento_unitario_t, '0.000000'), (9, m.mac_r_por_t, '#,##0.00')]:
        x = wsl.cell(r, c, float(v)); x.font = BLUE; x.number_format = f
    x = wsl.cell(r, 10, f'=IF(E{r}="pendente","",INDEX({BASE_RNG},MATCH({RIO},{BASE_COD},0),MATCH(E{r},{BASE_HDR},0)))'); x.font = GREEN; x.number_format = '#,##0'
    if m.id == 20:      # esgoto: coeficiente não calibrável no Rio (ver Leia-me)
        x = wsl.cell(r, 11, f'=F{r}/G{r}'); x.font = NF; y = wsl.cell(r, 12, 1.0); y.font = BLUE
    else:
        x = wsl.cell(r, 11, f'=IF(E{r}="pendente","",F{r}/J{r})'); x.font = NF; y = wsl.cell(r, 12, f'=IF(E{r}="pendente","",G{r}/J{r})'); y.font = NF
    x.number_format = y.number_format = '0.00000000'
    for c, v in [(13, m.qtd_fixa_rio_base), (14, m.qtd_fixa_rio_teto)]:
        x = wsl.cell(r, c, 'não se aplica' if pd.isna(v) else float(v)); x.font = BLUE; x.number_format = '#,##0.00'
    x = wsl.cell(r, 15, m.coluna_teto_seeg if isinstance(m.coluna_teto_seeg, str) and m.coluna_teto_seeg else SEM_COL); x.font = BLUE
    for c, v in [(19, m.abat_base_tabela2_t), (20, m.abat_scaleup_tabela4_t)]:
        x = wsl.cell(r, c, float(v)); x.font = BLUE; x.number_format = '#,##0'
    # conferência do Rio dentro da planilha (critério de aceite 1)
    qb = f'IF(ISNUMBER(M{r}),M{r},J{r}*K{r})'; qt = f'IF(ISNUMBER(N{r}),N{r},J{r}*L{r})'
    x = wsl.cell(r, 21, f'=H{r}*{qb}/S{r}'); x.font = NF; x.number_format = '0.0000'
    x = wsl.cell(r, 22, f'=H{r}*{qt}/T{r}'); x.font = NF; x.number_format = '0.0000'
    x = wsl.cell(r, 23, POP_MIN.get(int(m.id), 'não se aplica')); x.font = BLUE; x.number_format = '#,##0'
wsl.cell(26, 2, 'Parâmetros').font = BF
wsl.cell(27, 2, 'RSU coletado per capita do Rio (t/hab·ano) = teto do Lixo Zero no Rio ÷ população do Rio com coleta — aplicado a todos os municípios (PROVISÓRIO)').font = NF
x = wsl.cell(27, 3, f'=G19/INDEX(Base_municipal!$S$2:$S${ULT},MATCH({RIO},{BASE_COD},0))'); x.font = NF; x.number_format = '0.000000'
wsl.cell(28, 2, 'Código IBGE do município de calibração (Rio de Janeiro)').font = NF; x = wsl.cell(28, 3, RIO); x.font = BLUE
wsl.cell(30, 2, 'Colunas U e V: 1,0000 significa que o Rio reproduz a Tabela 2 (base) e a Tabela 4 (teto), antes dos tetos do SEEG. O esgotamento (20) não reproduz por decisão do autor: usa o estoque do Censo. Medidas com "quantidade fixa no Rio" usam a quantidade do relatório.').font = IT
wsl.freeze_panes = 'C2'
assert int(bib.id.iloc[17]) == 18     # G19 = quantidade teto do Lixo Zero

# ---- Calculadora
wsc = wb.create_sheet('Calculadora')
wsc['A1'] = 'Calculadora de MACC sintética v2 — provisório'; wsc['A1'].font = Font(name=A, bold=True, size=13, color=NAVY)
wsc['A3'] = 'Código IBGE do município'; wsc['A3'].font = BF
x = wsc['C3']; x.value = RIO; x.fill = YEL; x.font = Font(name=A, size=11, bold=True, color='0000FF')
wsc['D3'] = '← digite aqui (lista de códigos na aba Base_municipal)'; wsc['D3'].font = IT
wsc['C9'] = f'=MATCH($C$3,{BASE_COD},0)'; wsc['A9'] = 'Linha na base (auxiliar)'
for r, (t, col, f) in enumerate([('Município', 2, None), ('UF', 3, None), ('Arquétipo v2', 4, None), ('Nome do arquétipo', 5, None), ('População (Censo 2022)', 6, '#,##0')], 4):
    wsc.cell(r, 1, t).font = BF; x = wsc.cell(r, 3, f'=INDEX({BASE_RNG},$C$9,{col})'); x.font = GREEN
    if f: x.number_format = f
wsc['A9'].font = NF; wsc['C9'].font = NF
H0 = 12; R0 = 13; RN = R0 + len(bib) - 1
CC = ['ID', 'Medida', 'Setor', 'Elegível (S/C/N)', 'Indicador de estoque', 'Estoque local', 'Quantidade — base', 'Quantidade — teto', 'Potencial bruto — base (t)', 'Potencial bruto — teto (t)',
      'Coluna do teto SEEG', 'Teto SEEG do subsetor (t)', 'Após teto por medida — base', 'Após teto por medida — teto', 'Fator do teto do subsetor — base', 'Fator do teto do subsetor — teto',
      'POTENCIAL BASE (tCO₂e/ano)', 'POTENCIAL TETO (tCO₂e/ano)', 'MAC (R$/tCO₂e)', 'Custo anual — base (R$)', 'Competência', 'Status', 'Acréscimo do teto sobre a base (t)']
header(wsc, H0, CC, [26, 52, 20, 9, 22, 14, 13, 13, 14, 14, 30, 14, 14, 14, 11, 11, 16, 16, 12, 16, 34, 50, 16])
KR = f'$K${R0}:$K${RN}'
for i, r in enumerate(range(R0, RN + 1)):
    l = i + 2
    cel = {1: f'=Biblioteca!A{l}', 2: f'=Biblioteca!B{l}', 3: f'=Biblioteca!C{l}',
           4: f'=IF(AND(ISNUMBER(Biblioteca!W{l}),$C$8<Biblioteca!W{l}),"N",INDEX({ELE_RNG},MATCH(A{r},Elegibilidade!$A$2:$A$23,0),MATCH($C$6,{ELE_HDR},0)))',
           5: f'=Biblioteca!E{l}',
           6: f'=IF(E{r}="pendente","",INDEX({BASE_RNG},$C$9,MATCH(E{r},{BASE_HDR},0)))',
           7: f'=IF(AND($C$3=Biblioteca!$C$28,ISNUMBER(Biblioteca!M{l})),Biblioteca!M{l},IF(E{r}="pendente","",F{r}*Biblioteca!K{l}))',
           8: f'=IF(AND($C$3=Biblioteca!$C$28,ISNUMBER(Biblioteca!N{l})),Biblioteca!N{l},IF(E{r}="pendente","",F{r}*Biblioteca!L{l}))',
           9: f'=IF(D{r}="N",0,IF(ISNUMBER(G{r}),Biblioteca!H{l}*G{r},""))',
           10: f'=IF(D{r}="N",0,IF(ISNUMBER(H{r}),Biblioteca!H{l}*H{r},""))',
           11: f'=Biblioteca!O{l}',
           12: f'=IF(K{r}="{SEM_COL}","{SEM}",INDEX({BASE_RNG},$C$9,MATCH(K{r},{BASE_HDR},0)))',
           13: f'=IF(ISNUMBER(I{r}),IF(ISNUMBER(L{r}),MIN(I{r},L{r}),I{r}),"")',
           14: f'=IF(ISNUMBER(J{r}),IF(ISNUMBER(L{r}),MIN(J{r},L{r}),J{r}),"")',
           15: f'=IF(ISNUMBER(L{r}),MIN(1,L{r}/MAX(SUMIF({KR},K{r},$M${R0}:$M${RN}),0.000000001)),1)',
           16: f'=IF(ISNUMBER(L{r}),MIN(1,MAX(L{r}-SUMIF({KR},K{r},$Q${R0}:$Q${RN}),0)/MAX(SUMIF({KR},K{r},$W${R0}:$W${RN}),0.000000001)),1)',
           17: f'=IF(ISNUMBER(M{r}),M{r}*O{r},"sem indicador")', 18: f'=IF(ISNUMBER(N{r}),Q{r}+W{r}*P{r},"sem indicador")',
           23: f'=IF(AND(ISNUMBER(N{r}),ISNUMBER(Q{r})),MAX(N{r}-Q{r},0),"")',
           19: f'=Biblioteca!I{l}', 20: f'=IF(ISNUMBER(Q{r}),Q{r}*S{r},"")', 21: f'=Biblioteca!P{l}', 22: f'=Biblioteca!Q{l}'}
    for c, f in cel.items():
        x = wsc.cell(r, c, f); x.font = GREEN if c in (1, 2, 3, 5, 11, 19, 21, 22) else (BF if c in (17, 18) else NF)
        if c in (6, 7, 8, 9, 10, 12, 13, 14, 17, 18, 19, 20, 23): x.number_format = '#,##0.00' if c in (7, 8) else '#,##0'
        if c in (15, 16): x.number_format = '0.0000'
        if c == 4: x.alignment = Alignment(horizontal='center')
        if c in (17, 18): x.fill = GRAY
T = RN + 1
wsc.cell(T, 2, 'TOTAL do município').font = BF
for c in (17, 18, 20):
    x = wsc.cell(T, c, f'=SUM({CL(c)}{R0}:{CL(c)}{RN})'); x.font = BF; x.number_format = '#,##0'
wsc.cell(T + 1, 2, 'MAC médio ponderado — base (R$/tCO₂e)').font = NF
x = wsc.cell(T + 1, 17, f'=IF(Q{T}>0,T{T}/Q{T},0)'); x.font = NF; x.number_format = '#,##0.00'
wsc.cell(T + 2, 2, 'Medidas com potencial > 0 (base)').font = NF; wsc.cell(T + 2, 17, f'=COUNTIF(Q{R0}:Q{RN},">0")').font = NF
r20 = R0 + 19; l20 = 21; E = T + 4
wsc.cell(E, 2, 'Esgotamento (medida 20): valores alternativos para comparação (o modelo usa o estoque do Censo em todos os municípios, inclusive no Rio)').font = BF
for k, (t, col) in enumerate([('Estoque: população em solução precária (Censo 2022)', 'pop_esgoto_precario'), ('Limite superior: população sem rede (inclui fossa séptica)', 'pop_sem_rede_esgoto')], 1):
    wsc.cell(E + k, 2, t).font = NF
    est = f'INDEX({BASE_RNG},$C$9,MATCH("{col}",{BASE_HDR},0))'
    for c, coef in ((17, 'K'), (18, 'L')):
        bruto = f'IF(D{r20}="N",0,Biblioteca!H{l20}*{est}*Biblioteca!{coef}{l20})'
        x = wsc.cell(E + k, c, f'=IF(ISNUMBER(L{r20}),MIN({bruto},L{r20}),{bruto})'); x.font = NF; x.number_format = '#,##0'
wsc.cell(E + 4, 2, 'PROVISÓRIO. "sem indicador" = medida sem indicador de estoque nacional (só o Rio tem valor). Fatores < 1 nas colunas O e P indicam corte pelo teto do SEEG.').font = IT
wsc.freeze_panes = wsc.cell(R0, 3)
wb.move_sheet('Calculadora', offset=-3)       # ordem: Leia-me, Calculadora, Base_municipal, Elegibilidade, Biblioteca
wb.move_sheet('Biblioteca', offset=-1)        # -> Leia-me, Calculadora, Base_municipal, Biblioteca, Elegibilidade
for w in wb.worksheets:
    for row in w.iter_rows():
        for c in row:
            if c.value is not None and c.font.name != A: c.font = Font(name=A, size=c.font.size or 10, bold=c.font.bold, italic=c.font.italic, color=c.font.color)
wb.save(F6 / 'Modelo_MACC_sintetica_v2.xlsx')
print('planilha:', [w.title for w in wb.worksheets])

# =====================================================================  DADOS DA APLICAÇÃO WEB
APP = F6 / 'app_web_v2'; APP.mkdir(exist_ok=True)
shutil.copyfile(F6 / 'app_web/estados.json', APP / 'estados.json')
n1 = lambda v: None if pd.isna(v) else round(float(v), 3)
linhas = []
for m in base.itertuples(index=False):
    linhas.append(json.dumps([int(m.codigo_ibge), m.nome, m.uf, int(m.arquetipo[1:]), round(m.latitude, 3), round(m.longitude, 3), int(m.populacao), n1(m.pop_urbana), int(m.onibus), int(m.automoveis),
                              int(m.caminhoes), n1(m.pop_com_coleta), n1(m.pop_esgoto_precario), n1(m.teto_seeg_transp_passageiros), n1(m.teto_seeg_transp_carga),
                              n1(m.teto_seeg_disposicao_final), n1(m.teto_seeg_efluentes_domesticos)], ensure_ascii=False))
(APP / 'municipios.json').write_text('[\n' + ',\n'.join(linhas) + '\n]\n', encoding='utf-8')

CURTO = {1: 'Expansão da frota BRT (Euro VI)', 2: 'Eletrificação do BRT', 3: 'Ampliação do BRS', 4: 'Eletrificação dos ônibus municipais (SPPO)', 5: 'Eletrificação do ônibus escolar', 6: 'Eletrificação de táxis',
         7: 'Eletropostos públicos', 8: 'Hubs logísticos com caminhões elétricos', 9: 'Extensão do VLT', 10: 'VLP elétrico guiado', 11: 'Ciclovias', 12: 'Bicicletas compartilhadas',
         13: 'Geração fotovoltaica distribuída', 14: 'Iluminação pública LED', 15: 'Backup a gás natural em data centers', 16: 'Shore power', 17: 'Compressão de purgas de gás (Purga Zero)',
         18: 'Tratamento de resíduos com recuperação energética', 19: 'Biometanização de grandes geradores', 20: 'Universalização do esgotamento sanitário',
         21: 'Urbanização de assentamentos precários', 22: 'Reflorestamento de Mata Atlântica'}
IND = {'populacao': 'pop', 'pop_urbana': 'urb', 'onibus': 'oni', 'automoveis': 'aut', 'caminhoes': 'cam', 'rsu_coletado_t_ano': 'rsu', 'pop_esgoto_precario': 'pre', 'pendente': 'pend'}
TT = {'teto_seeg_transp_passageiros': 'pas', 'teto_seeg_transp_carga': 'car', 'teto_seeg_disposicao_final': 'dis', 'teto_seeg_efluentes_domesticos': 'efl'}
comp = lambda c: 'Municipal' if c.startswith('Municipal') else ('Compartilhada' if c.startswith('Compartilhada') else 'Outras esferas')
E_ = ele.set_index('id'); nn = lambda v: None if pd.isna(v) else float(v)
TAB = {int(m.id): (float(m.abat_base_tabela2_t), float(m.abat_scaleup_tabela4_t)) for m in bib.itertuples(index=False)}
rio = base[base.codigo_ibge == RIO].iloc[0]
medidas = [dict(id=int(m.id), nome=CURTO[m.id], setor=m.setor, ind=IND[m.indicador_estoque_local], el=''.join(E_.loc[m.id, a] for a in ARQ), comp=comp(m.competencia),
                abat=float(m.abatimento_unitario_t), mac=float(m.mac_r_por_t), popMin=POP_MIN.get(int(m.id)), coefBase=nn(m.coef_base), coefTeto=nn(m.coef_teto), fixaRioBase=nn(m.qtd_fixa_rio_base), fixaRioTeto=nn(m.qtd_fixa_rio_teto),
                teto=TT.get(m.coluna_teto_seeg if isinstance(m.coluna_teto_seeg, str) else '', None)) for m in bib.itertuples(index=False)]
mc = json.load(open(V2 / 'mcda/mcda_app.json', encoding='utf-8'))
modelo = dict(versao='v2 (provisório)', rio=RIO, rsuPerCapitaRio=float(bib.loc[bib.id == 18, 'qtd_teto_rio'].iloc[0] / rio.pop_com_coleta),
              arquetipos={a[1:]: perf.set_index('arquetipo').nome_arquetipo[a] for a in ARQ}, medidas=medidas, mcda=mc, esgotoRioTabela=dict(b=TAB[20][0], t=TAB[20][1]))
(APP / 'modelo.json').write_text(json.dumps(modelo, ensure_ascii=False, indent=1), encoding='utf-8')
print('app:', {f.name: f.stat().st_size for f in sorted(APP.iterdir())})
