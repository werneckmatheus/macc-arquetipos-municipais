"""Gera a planilha de métodos (02_metodos) e o modelo preliminar de MACC sintética (06_ferramenta)."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment
from openpyxl.worksheet.datavalidation import DataValidation
R = Path(__file__).resolve().parents[2]
A='Arial'; NAVY='1B365D'
HF=Font(name=A,bold=True,color='FFFFFF',size=10); HFILL=PatternFill('solid',fgColor=NAVY)
NF=Font(name=A,size=10); BF=Font(name=A,size=10,bold=True); BLUE=Font(name=A,size=10,color='0000FF'); GREEN=Font(name=A,size=10,color='008000')
YEL=PatternFill('solid',fgColor='FFFF00'); GRAY=PatternFill('solid',fgColor='F2F2F2')
WR=Alignment(wrap_text=True,vertical='top')
def header(ws,row,cols,widths):
    for i,(c,w) in enumerate(zip(cols,widths),1):
        x=ws.cell(row,i,c); x.font=HF; x.fill=HFILL; x.alignment=Alignment(wrap_text=True,vertical='center'); ws.column_dimensions[get_column_letter(i)].width=w
def rows(ws,start,data):
    for r,vals in enumerate(data,start):
        for c,v in enumerate(vals,1):
            x=ws.cell(r,c,v); x.font=NF; x.alignment=WR
def title(ws,t,sub=None):
    ws['A1']=t; ws['A1'].font=Font(name=A,bold=True,size=13,color=NAVY)
    if sub: ws['A2']=sub; ws['A2'].font=Font(name=A,size=10,italic=True)

# ---------------- medidas (comum às duas planilhas) ----------------
T2={1:(22248,-4356,'300 articulados Euro VI'),2:(13834,-418,'102 articulados elétricos'),3:(14569,-709,'100 km de faixas'),4:(75701,776,'1.000 ônibus elétricos'),5:(2429,1545,'54 ônibus escolares'),6:(65336,-800,'5.000 táxis elétricos'),7:(7645,-2949,'100 pontos DC 50 kW'),8:(9746,-2450,'800 VUCs elétricos'),9:(7225,22252,'27,8 km de novas linhas'),10:(2083,28393,'60,4 km / 50 composições'),11:(3061,-3706,'1.069 km de ciclovias'),12:(737,7143,'4.485 bicicletas'),13:(27336,-8145,'414 MWp'),14:(2602,-2518,'65.000 luminárias'),15:(4938,63659,'3,2 GW / 13 h/ano'),16:(9947,66,'1 berço / 84 escalas'),17:(41365,-64.58,'2 mi Nm³/ano'),18:(601155,237,'3.000 t/dia de RSU'),19:(9801,649,'9.000 t/ano de FORSU'),20:(213305,293,'1,5 mi hab'),21:(22514,4664,'50.000 domicílios'),22:(12403,388,'1.200 ha')}
REF_RIO={20:(1500000,'Referência do projeto no Rio: 1,5 milhão de habitantes atendidos (Tabela 2). Usar a população sem rede do Censo (~317 mil) inflava o potencial nacional para o dobro das emissões de efluentes domésticos do SEEG.')}
ARQ=['A1','A2','A3','A4','A5','A6','A7']
MED=[ # id, medida, setor, indicador de escala, elegibilidade A1..A7, competência
(1,'Expansão da frota BRT (ônibus Euro VI)','Transportes','pop_urbana','S N C N N N N','Municipal (concessão)'),
(2,'Eletrificação do BRT','Transportes','pop_urbana','S N C N N N N','Municipal (concessão)'),
(3,'Ampliação do BRS (faixas exclusivas)','Transportes','pop_urbana','S S S N C N N','Municipal'),
(4,'Eletrificação do SPPO (ônibus municipais)','Transportes','pop_urbana','S S S C C N N','Municipal (concessão)'),
(5,'Eletrificação do ônibus escolar','Transportes','pop_total','S S S S S S S','Municipal'),
(6,'Eletrificação de táxis','Transportes','pop_urbana','S S S S C N N','Compartilhada (regulação municipal, adesão privada)'),
(7,'Eletropostos públicos (Eletroposto Carioca)','Transportes','pop_urbana','S S S S C N N','Compartilhada (município + agentes privados)'),
(8,'Hubs logísticos com caminhões elétricos (Laneshift E-Truck Hubs)','Transportes','pop_urbana','S C N N N N N','Compartilhada (município + agentes privados)'),
(9,'Extensão do VLT','Transportes','pop_urbana','S N N N N N N','Municipal (concessão)'),
(10,'VLP elétrico guiado','Transportes','pop_urbana','S N N N N N N','Municipal (concessão)'),
(11,'Ciclovias (CicloRIO)','Transportes','pop_urbana','S S S S S C N','Municipal'),
(12,'Bicicletas compartilhadas (BikeRIO)','Transportes','pop_urbana','S C C N N N N','Municipal'),
(13,'Geração fotovoltaica distribuída (Solário Carioca)','Energia estacionária','pop_total','S S S S S S S','Municipal'),
(14,'Iluminação pública LED','Energia estacionária','pop_urbana','S S S S S S S','Municipal'),
(15,'Backup a gás natural em data centers','Energia estacionária','pendente','S N N N N N N','Privada'),
(16,'Shore power (energia em terra para navios)','Energia estacionária','pendente','C C N N N N N','Federal/estadual/privada (autoridade portuária)'),
(17,'Compressão portátil de purgas de gás (Purga Zero)','Energia estacionária','pendente','S C C N N N N','Estadual (concessão de gás canalizado)'),
(18,'Tratamento de resíduos com recuperação energética (Lixo Zero UTM + WTE)','Resíduos','pop_com_coleta','S C C C C C C','Municipal (consórcio fora de A1)'),
(19,'Biometanização de resíduos de grandes geradores','Resíduos','pop_com_coleta','S S S C C N N','Compartilhada (município + grandes geradores)'),
(20,'Universalização do esgotamento sanitário','Saneamento','pop_sem_esgoto','S S S S S S S','Compartilhada (titularidade municipal, concessão frequentemente estadual)'),
(21,'Urbanização de assentamentos precários (Morar Carioca)','Saneamento e habitação','pendente','S C C N C N N','Municipal'),
(22,'Reflorestamento de Mata Atlântica (Refloresta Rio)','Soluções baseadas na natureza','pendente','S S S S S S S','Municipal'),
]
IND={'pop_total':'População residente (Censo 2022)','pop_urbana':'População urbana (Censo 2022)',
     'pop_sem_esgoto':'População em domicílios sem rede de esgoto (Censo 2022)','pop_com_coleta':'População em domicílios com coleta de lixo (Censo 2022)',
     'area_km2':'Área territorial (proxy fraca; substituir por área degradada/APP do MapBiomas)','pendente':'Indicador ainda sem base nacional nesta versão'}

# ================= 1) PLANILHA DE MÉTODOS =================
wb=Workbook(); ws=wb.active; ws.title='Leia-me'
title(ws,'Métodos do estudo — Integração MACC, MCDA e arquétipos municipais','Planilha-guia da tese (versão preliminar, nov/2026). Descreve etapas, variáveis, medidas, critérios e regras; os cálculos estão nas pastas 03_modelagem e 06_ferramenta.')
for i,t in enumerate(['Abas:','• Etapas — o que cada etapa faz, com que método, dados e produto.','• Variaveis_arquetipos — dicionário das variáveis da clusterização e status de cada base.',
 '• Medidas_e_regras — biblioteca de medidas da MACC Rio, indicador que escala cada uma, elegibilidade por arquétipo e competência federativa.',
 '• Arquetipos — descrição dos 7 arquétipos preliminares.','• Criterios_MCDA — critérios C1–C6, indicadores, sentido de preferência e fontes.',
 '• Perfis_de_peso — perfis de decisão; pesos a elicitar por AHP com o painel (por ora, pesos iguais).','',
 'Atenção: nomes das medidas, elegibilidade e competência são uma primeira proposta, a conferir com as fichas do Anexo III do relatório MACC Rio.'],4):
    ws.cell(i,1,t).font=NF
ws.column_dimensions['A'].width=140

ws=wb.create_sheet('Etapas'); title(ws,'Etapas metodológicas')
header(ws,3,['Etapa','Objetivo','Métodos','Dados','Produto','Status nesta versão'],[30,45,45,45,35,40])
rows(ws,4,[
('1. Parametrização da base municipal','Converter as medidas municipais da MACC Rio em funções de custo e abatimento dependentes de variáveis locais','Engenharia econômica (CAPEX, OPEX, FRC); ASIF e IPCC Tier 2; funções de escala','Fichas do Anexo III (MACC Rio 2030); IPP (2025); EPE; ANP','Biblioteca paramétrica de medidas','Potencial e MAC da escala base do Rio carregados (Tabela 2); funções de escala pendentes'),
('2. Arquétipos municipais','Agrupar os municípios por variáveis que determinam elegibilidade e potencial das medidas','Padronização; PCA; K-means++, Ward, GMM; Silhueta, Calinski-Harabasz, Davies-Bouldin','Censo 2022; PIB 2021; Atlas Brasil 2010 (provisório); SEEG; SENATRAN; REGIC; MapBiomas; Siconfi','Tipologia nacional de arquétipos','Rodada exploratória com 10 variáveis e k = 7 (03_modelagem)'),
('3. Curvas sintéticas e validação','Instanciar MACCs por município a partir do arquétipo e dos dados locais; validar contra municípios de controle','Matriz de elegibilidade; multiplicador de escala M = indicador municipal ÷ indicador do Rio; preços regionais; erro relativo e τ de Kendall','BEN/EPE; ANEEL; ANP; inventários e planos climáticos de 2–3 capitais','Curvas MACC sintéticas validadas; fração do potencial sob competência municipal','Calculadora e rodada nacional com escala linear (06_ferramenta e 03_modelagem/saidas); validação pendente'),
('4. Acoplamento MACC-MCDA','Priorizar as medidas por múltiplos critérios e testar a robustez','AHP por perfil de decisão; PROMETHEE II (TOPSIS como teste); SMAA alimentada pelas distribuições do Monte Carlo','Painel de especialistas e gestores; OMS; IEMA; RAIS','Índice Multicritério de Priorização Climática (IMPC)','Critérios definidos; pesos a elicitar'),
('5. Ferramenta e incertezas','Disponibilizar o método e propagar incertezas técnico-econômicas','Python (aplicação aberta); Monte Carlo sobre preços, taxa de desconto e parâmetros técnicos','Etapas 1–4','Ferramenta aberta e análise de robustez','Protótipo em planilha (06_ferramenta)')])

ws=wb.create_sheet('Variaveis_arquetipos'); title(ws,'Dicionário de variáveis da clusterização')
header(ws,3,['Variável','Eixo','Descrição','Fonte','Ano','Status','Por que importa para as medidas'],[26,20,45,40,8,26,50])
rows(ws,4,[
('log_populacao','Demografia','log10 da população residente','IBGE, Censo 2022 (SIDRA 4714)',2022,'Usada (compilação GitHub)','Escala dos sistemas de transporte e resíduos'),
('log_densidade','Demografia','log10 de hab/km²','IBGE, Censo 2022 (SIDRA 4714)',2022,'Usada (compilação GitHub)','Viabilidade de transporte coletivo e ciclovias'),
('pct_pop_urbana','Demografia','% da população em situação urbana','IBGE, Censo 2022 (SIDRA 9923)',2022,'Usada (compilação GitHub)','Base urbana das medidas de mobilidade e iluminação'),
('log_pib_per_capita','Economia','log10 do PIB per capita','IBGE, PIB dos Municípios (SIDRA 5938)',2021,'Usada (compilação GitHub)','Capacidade de investimento e perfil de consumo'),
('pct_vab_agro','Economia','% do VAB da agropecuária','IBGE, PIB dos Municípios (SIDRA 5938)',2021,'Usada (compilação GitHub)','Peso de AFOLU e de medidas rurais'),
('pct_emp_industria_2010','Economia','% dos ocupados na indústria extrativa e de transformação','Atlas Brasil 2010 (pacote abjData)',2010,'Usada provisoriamente — trocar por RAIS ou VAB industrial','Relevância de IPPU e energia industrial'),
('pct_esgoto_rede','Saneamento','% de domicílios ligados à rede de esgoto','IBGE, Censo 2022 (SIDRA 6805)',2022,'Usada (compilação GitHub)','Potencial da universalização do esgotamento'),
('pct_agua_rede','Saneamento','% de domicílios ligados à rede de água','IBGE, Censo 2022 (SIDRA 6803)',2022,'Usada (compilação GitHub)','Grau de infraestrutura urbana'),
('pct_lixo_coletado','Resíduos','% de domicílios com coleta de lixo','IBGE, Censo 2022 (SIDRA 6892)',2022,'Usada (compilação GitHub)','Potencial das medidas de resíduos'),
('emissões per capita por setor','Emissões','tCO₂e/hab em energia, transportes, resíduos, IPPU e AFOLU','SEEG Municípios',None,'Pendente (download manual)','Perfil setorial que define a carteira de mitigação'),
('frota por tipo / hab','Transportes','Automóveis, motos, ônibus, caminhões por habitante','SENATRAN — Frota de veículos por município',None,'Pendente','Escala das medidas de eletrificação'),
('nível REGIC','Hierarquia urbana','Metrópole, capital regional, centro sub-regional…','IBGE, REGIC 2018',2018,'Pendente','Separar metrópoles dentro do arquétipo A1'),
('% cobertura florestal / pastagem degradada','Uso do solo','Participação das classes de uso do solo','MapBiomas',None,'Pendente','Potencial de restauração e AFOLU'),
('receita corrente líquida per capita','Capacidade fiscal','Receita municipal por habitante','Siconfi/FINBRA',None,'Pendente','Capacidade de investimento (critério C6)')])

ws=wb.create_sheet('Medidas_e_regras'); title(ws,'Biblioteca de medidas, indicador de escala, elegibilidade e competência','Elegibilidade: S = elegível; C = condicional (consórcio intermunicipal ou avaliação caso a caso); N = não elegível. Medidas a conferir com o Anexo III da MACC Rio.')
header(ws,3,['ID','Medida','Setor','Indicador de escala','Descrição do indicador']+ARQ+['Competência'],[5,44,22,16,45]+[6]*7+[45])
for r,(i,m,s,ind,el,comp) in enumerate(MED,4):
    vals=[i,m,s,ind,IND[ind]]+el.split()+[comp]
    for c,v in enumerate(vals,1):
        x=ws.cell(r,c,v); x.font=NF; x.alignment=WR if c in (2,5,13) else Alignment(horizontal='center',vertical='top')
        if c in range(6,13): x.fill=PatternFill('solid',fgColor={'S':'D5F5E3','C':'FCF3CF','N':'F2F2F2'}[v])

ws=wb.create_sheet('Arquetipos'); title(ws,'Arquétipos preliminares (k = 7)','Ver 03_modelagem/saidas/Arquetipos_preliminar.xlsx para perfis completos e a lista de municípios.')
prof=pd.read_excel(R/'03_modelagem/saidas/Arquetipos_preliminar.xlsx',sheet_name='Perfil_arquetipos')
header(ws,3,['Arquétipo','Nome','Nº de municípios','População (milhões)','Mediana da população','Mediana da densidade (hab/km²)','Mediana % urbana','Mediana % esgoto em rede','Exemplos'],[10,48,12,12,14,14,12,12,70])
prof=prof.rename(columns={'exemplos (maiores)':'exemplos'})
for r,p in enumerate(prof.itertuples(index=False),4):
    vals=[p.arquetipo,p.nome_arquetipo,p.n_municipios,p.populacao_total/1e6,p.mediana_populacao,p.mediana_densidade_hab_km2,p.mediana_pct_pop_urbana,p.mediana_pct_esgoto_rede,p.exemplos]
    for c,v in enumerate(vals,1):
        x=ws.cell(r,c,v); x.font=NF; x.alignment=WR
        if c==4: x.number_format='#,##0.0'
        if c in (5,6): x.number_format='#,##0'
        if c in (7,8): x.number_format='0.0'

ws=wb.create_sheet('Criterios_MCDA'); title(ws,'Critérios da análise multicritério')
header(ws,3,['Critério','Nome','Indicador(es)','Unidade','Sentido','Fonte prevista'],[9,32,55,18,12,40])
rows(ws,4,[
('C1','Custo-efetividade','Custo marginal de abatimento (MAC) da medida','R$/tCO₂e','Minimizar','MACC sintética (Etapa 3)'),
('C2','Escala e dinâmica do abatimento','Abatimento anual; tempo de implantação; risco de lock-in','tCO₂e/ano; anos; escala ordinal','Maximizar','MACC sintética; fichas; literatura'),
('C3','Saúde pública','Redução da exposição populacional a MP2,5 e NOx','escala ordinal ou t/ano ponderada por população','Maximizar','OMS; IEMA; fatores de emissão de poluentes locais'),
('C4','Emprego e justiça climática','Empregos locais gerados; atendimento a populações vulneráveis','empregos/R$ milhão; escala ordinal','Maximizar','RAIS; matriz insumo-produto; Censo 2022 (favelas e comunidades urbanas)'),
('C5','Sinergia com adaptação','Contribuição para inundações, ilhas de calor e segurança hídrica','escala ordinal','Maximizar','Painel de especialistas; planos de adaptação'),
('C6','Viabilidade institucional e financeira','Competência municipal sobre o ativo; CAPEX ÷ receita municipal; acesso a financiamento climático','escala ordinal; %','Maximizar viabilidade','Aba Medidas_e_regras; Siconfi')])

ws=wb.create_sheet('Perfis_de_peso'); title(ws,'Perfis de decisão e pesos','Pesos definitivos virão da elicitação AHP com o painel (razão de consistência < 0,10). Células amarelas: preencher após a elicitação.')
header(ws,3,['Critério','Pesos iguais (referência)','Restrição orçamentária','Saúde e equidade','Descarbonização máxima'],[14,22,22,22,22])
for r,cid in enumerate(['C1','C2','C3','C4','C5','C6'],4):
    ws.cell(r,1,cid).font=NF
    x=ws.cell(r,2,1/6); x.font=BLUE; x.number_format='0.0%'
    for c in (3,4,5): ws.cell(r,c).fill=YEL; ws.cell(r,c).number_format='0.0%'
ws.cell(10,1,'Soma').font=BF
for c in range(2,6):
    L=get_column_letter(c); x=ws.cell(10,c,f'=SUM({L}4:{L}9)'); x.font=BF; x.number_format='0.0%'
ws['A12']='Pesos iguais: referência neutra até a elicitação; não representam julgamento de especialistas.'; ws['A12'].font=Font(name=A,size=9,italic=True)
(R/'02_metodos').mkdir(exist_ok=True); wb.save(R/'02_metodos/Metodos_do_estudo.xlsx')

# ================= 2) MODELO PRELIMINAR DE MACC SINTÉTICA =================
mun=pd.read_csv(R/'03_modelagem/saidas/arquetipos_municipios_preliminar.csv')
b=pd.read_csv(R/'01_dados/processados/base_municipal_preliminar.csv')[['codigo_ibge','pct_pop_urbana','pct_esgoto_rede','pct_lixo_coletado','populacao','area_km2']]
mun=mun[['codigo_ibge','nome','uf','arquetipo','nome_arquetipo']].merge(b,on='codigo_ibge').sort_values(['uf','nome'])
wb=Workbook(); ws=wb.active; ws.title='Leia-me'
title(ws,'Modelo preliminar de MACC sintética por município','Protótipo da Etapa 3: escala linear das medidas do Rio para qualquer município, filtrada pela elegibilidade do arquétipo.')
L=['Como usar:',
 '1. A aba Biblioteca já traz o potencial (tCO₂e/ano) e o MAC (R$/tCO₂e) de cada medida no Rio, na escala base (Tabela 2 do Relatório Final MACC Rio 2030). Os valores em azul podem ser trocados, por exemplo pelos do cenário Scale-Up.',
 '2. Na aba Calculadora, digite o código IBGE do município na célula amarela C3 (ex.: 3550308 São Paulo; 3304557 Rio de Janeiro; 1500602 Altamira).',
 '3. A calculadora mostra o arquétipo, a elegibilidade de cada medida, o multiplicador de escala M e o potencial sintético.','',
 'Lógica: potencial_município = elegível × M × potencial_Rio, com M = indicador do município ÷ indicador do Rio. O MAC é mantido igual ao do Rio.',
 'Limitações desta versão: escala linear a partir da escala base do Rio (não do teto físico) (sem efeitos de escala nem preços regionais), indicadores de escala provisórios e medidas com indicador "pendente" sem cálculo.',
 'Cores: amarelo = entrada do usuário; azul = valor fixo; verde = vínculo com outra aba; preto = fórmula.',
 'Dados municipais: Censo 2022 e PIB 2021 (compilação pública do SIDRA no GitHub) e arquétipos preliminares de 03_modelagem.']
for i,t in enumerate(L,4): ws.cell(i,1,t).font=NF
ws.column_dimensions['A'].width=150
# Base
wsb=wb.create_sheet('Base_municipal')
cols=['codigo_ibge','nome','uf','arquetipo','nome_arquetipo','pop_total','pop_urbana','pop_sem_esgoto','pop_com_coleta','area_km2','pct_pop_urbana','pct_esgoto_rede','pct_lixo_coletado']
header(wsb,1,cols,[12,30,5,10,45,13,13,14,14,11,12,12,12])
for r,m in enumerate(mun.itertuples(index=False),2):
    for c,v in enumerate([m.codigo_ibge,m.nome,m.uf,m.arquetipo,m.nome_arquetipo],1): wsb.cell(r,c,v).font=NF
    x=wsb.cell(r,6,m.populacao); x.font=BLUE; x.number_format='#,##0'
    wsb.cell(r,7,f'=F{r}*K{r}/100').number_format='#,##0'
    wsb.cell(r,8,f'=F{r}*(1-L{r}/100)').number_format='#,##0'
    wsb.cell(r,9,f'=F{r}*M{r}/100').number_format='#,##0'
    for c,v,f in [(10,m.area_km2,'#,##0.0'),(11,m.pct_pop_urbana,'0.00'),(12,m.pct_esgoto_rede,'0.00'),(13,m.pct_lixo_coletado,'0.00')]:
        x=wsb.cell(r,c,v); x.font=BLUE; x.number_format=f
    for c in (7,8,9): wsb.cell(r,c).font=NF
N=len(mun)+1; wsb.freeze_panes='C2'; wsb.auto_filter.ref=f'A1:M{N}'
# Elegibilidade
wse=wb.create_sheet('Elegibilidade'); header(wse,1,['ID','Medida']+ARQ,[5,48]+[7]*7)
for r,(i,m,s,ind,el,comp) in enumerate(MED,2):
    wse.cell(r,1,i).font=NF; wse.cell(r,2,m).font=NF
    for c,v in enumerate(el.split(),3):
        x=wse.cell(r,c,v); x.font=BLUE; x.alignment=Alignment(horizontal='center'); x.fill=PatternFill('solid',fgColor={'S':'D5F5E3','C':'FCF3CF','N':'F2F2F2'}[v])
wse.cell(25,1,'S = elegível; C = condicional (consórcio ou avaliação caso a caso; entra no cálculo e é sinalizado); N = não elegível. Proposta inicial a validar.').font=Font(name=A,size=9,italic=True)
dv=DataValidation(type='list',formula1='"S,C,N"'); wse.add_data_validation(dv); dv.add('C2:I23')
# Biblioteca
wsl=wb.create_sheet('Biblioteca')
header(wsl,1,['ID','Medida','Setor','Indicador de escala','Valor do indicador no Rio','Potencial no Rio (tCO₂e/ano)','MAC no Rio (R$/tCO₂e)','Competência','Fonte'],[5,46,22,16,16,16,16,44,60])
for r,(i,m,s,ind,el,comp) in enumerate(MED,2):
    for c,v in enumerate([i,m,s,ind],1): wsl.cell(r,c,v).font=NF
    x=wsl.cell(r,5,f'=IF(D{r}="pendente","n.d.",INDEX(Base_municipal!$A$2:$M${N},MATCH(3304557,Base_municipal!$A$2:$A${N},0),MATCH(D{r},Base_municipal!$A$1:$M$1,0)))'); x.font=GREEN; x.number_format='#,##0'
    if i in REF_RIO: x.value=REF_RIO[i][0]; x.font=BLUE; x.comment=Comment(REF_RIO[i][1],'Modelo')
    for c,v in ((6,T2[i][0]),(7,T2[i][1])): x=wsl.cell(r,c,v); x.font=BLUE; x.number_format='#,##0;-#,##0'
    wsl.cell(r,8,comp).font=NF; wsl.cell(r,9,'Tabela 2 do Relatório Final MACC Rio 2030 (out/2026), escala base: '+T2[i][2]).font=Font(name=A,size=9,italic=True)
wsl['F1'].comment=Comment('Emissão evitada na escala base do Rio, Tabela 2 do Relatório Final MACC Rio 2030 (Centro Clima/COPPE/UFRJ, out/2026).','Modelo')
wsl['G1'].comment=Comment('MAC da Tabela 2 (R$/tCO₂e, preços de 2025, taxa de 8% a.a.). Negativo = custo negativo.','Modelo')
wsl.cell(25,1,'Valores da escala base (Tabela 2). Indicadores de escala são uma primeira proposta.').font=Font(name=A,size=9,italic=True)
# Calculadora
wc=wb.create_sheet('Calculadora',1)
title(wc,'Calculadora de MACC sintética (protótipo)')
wc['B3']='Código IBGE do município'; wc['B3'].font=BF; wc['C3']=1500602; wc['C3'].fill=YEL; wc['C3'].font=BLUE
lk=lambda col: f'INDEX(Base_municipal!${col}$2:${col}${N},MATCH($C$3,Base_municipal!$A$2:$A${N},0))'
for r,(lab,col,fmt) in enumerate([('Município','B',None),('UF','C',None),('Arquétipo','D',None),('Nome do arquétipo','E',None),('População (2022)','F','#,##0')],4):
    wc.cell(r,2,lab).font=NF; x=wc.cell(r,3,f'=IFERROR({lk(col)},"código não encontrado")'); x.font=GREEN
    if fmt: x.number_format=fmt
hdr=['ID','Medida','Setor','Elegibilidade no arquétipo','Indicador de escala','Indicador no município','Multiplicador M (mun ÷ Rio)','Potencial sintético (tCO₂e/ano)','MAC (R$/tCO₂e)','Competência','Observação']
for c,(h,w) in enumerate(zip(hdr,[5,44,20,13,15,15,14,16,13,40,40]),1):
    x=wc.cell(10,c,h); x.font=HF; x.fill=HFILL; x.alignment=Alignment(wrap_text=True,vertical='center'); wc.column_dimensions[get_column_letter(c)].width=w
for k,(i,m,s,ind,el,comp) in enumerate(MED):
    r=11+k; br=2+k
    wc.cell(r,1,f'=Biblioteca!A{br}'); wc.cell(r,2,f'=Biblioteca!B{br}'); wc.cell(r,3,f'=Biblioteca!C{br}')
    wc.cell(r,4,f'=IFERROR(INDEX(Elegibilidade!$C${br}:$I${br},MATCH($C$6,Elegibilidade!$C$1:$I$1,0)),"")')
    wc.cell(r,5,f'=Biblioteca!D{br}')
    wc.cell(r,6,f'=IF(E{r}="pendente","n.d.",IFERROR(INDEX(Base_municipal!$A$2:$M${N},MATCH($C$3,Base_municipal!$A$2:$A${N},0),MATCH(E{r},Base_municipal!$A$1:$M$1,0)),"n.d."))').number_format='#,##0'
    wc.cell(r,7,f'=IF(OR(F{r}="n.d.",Biblioteca!E{br}="n.d.",Biblioteca!E{br}=0),"n.d.",F{r}/Biblioteca!E{br})').number_format='0.000'
    wc.cell(r,8,f'=IF(D{r}="N",0,IF(OR(G{r}="n.d.",Biblioteca!F{br}=""),"",G{r}*Biblioteca!F{br}))').number_format='#,##0'
    wc.cell(r,9,f'=IF(OR(H{r}="",D{r}="N"),"",Biblioteca!G{br})').number_format='#,##0;-#,##0'
    wc.cell(r,10,f'=Biblioteca!H{br}')
    wc.cell(r,11,f'=IF(D{r}="N","Não elegível neste arquétipo",IF(E{r}="pendente","Indicador de escala ainda sem base nacional",IF(Biblioteca!F{br}="","Preencher o potencial do Rio na Biblioteca",IF(D{r}="C","Condicional: consórcio ou avaliação caso a caso",""))))')
    for c in range(1,12): wc.cell(r,c).font=GREEN if c in (1,2,3,5,10) else NF
T=11+len(MED)
wc.cell(T,2,'Total (medidas com potencial preenchido)').font=BF
x=wc.cell(T,8,f'=SUM(H11:H{T-1})'); x.font=BF; x.number_format='#,##0'
wc.cell(T+1,2,'Parcela do potencial sob competência exclusivamente municipal').font=NF
x=wc.cell(T+1,8,f'=IF(H{T}=0,"",SUMPRODUCT((LEFT(J11:J{T-1},9)="Municipal")*N(+H11:H{T-1}))/H{T})'); x.number_format='0.0%'
wc.cell(T+3,2,'Nota: o MAC é mantido igual ao do Rio (sem efeitos de escala nem preços regionais), como previsto para a versão preliminar.').font=Font(name=A,size=9,italic=True)
wc.freeze_panes='A11'
(R/'06_ferramenta').mkdir(exist_ok=True); wb.save(R/'06_ferramenta/Modelo_MACC_sintetica_preliminar.xlsx'); print('ok', N)
