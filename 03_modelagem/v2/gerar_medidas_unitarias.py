# -*- coding: utf-8 -*-
"""Agente TRANSFERENCIA — gera medidas_unitarias.csv (v2).
Todos os números vêm do Relatório Final "Curvas MACC Rio 2030 – Visão Integrada" (Centro Clima/COPPE/UFRJ, 26-10-2026):
Tabela 2 (escala base), Tabela 4 e Anexo II/Tabela A.II.1 (Scale-Up) e fichas do Anexo III.
A numeração `id` segue a lista MED do script 04; `ficha` é a ordem da ficha no Anexo III (a que o relatório cita como "Medida nn")."""
import csv, os
AQUI = os.path.dirname(os.path.abspath(__file__))
POP_RIO = 6211223            # Censo 2022 (relatório e base_municipal_preliminar.csv)
POP_COLETA_RIO = POP_RIO*0.9914   # pct_lixo_coletado do Rio na base
POP_SEM_REDE_RIO = POP_RIO*(1-0.949)  # pct_esgoto_rede do Rio na base
RSU_RIO = 3285000            # t/ano (9.000 t/dia, Anexo II linha 12)

# Tabela 2: abatimento (t/ano) e MAC (R$/t) — iguais ao dict T2 do script 04
T2={1:(22248,-4356),2:(13834,-418),3:(14569,-709),4:(75701,776),5:(2429,1545),6:(65336,-800),7:(7645,-2949),8:(9746,-2450),
    9:(7225,22252),10:(2083,28393),11:(3061,-3706),12:(737,7143),13:(27336,-8145),14:(2602,-2518),15:(4938,63659),16:(9947,66),
    17:(41365,-64.58),18:(601155,237),19:(9801,649),20:(213305,293),21:(22514,4664),22:(12403,388)}
# Tabela 4: abatimento no Scale-Up (t/ano)
T4={1:22248,2:66184,3:25175,4:300230,5:12145,6:450897,7:68576,8:73095,9:7225,10:2083,11:3061,12:737,13:109344,14:3202,
    15:4938,16:14328,17:137861,18:1803465,19:126500,20:307373,21:233709,22:82687}

# Reconstrução independente do abatimento a partir dos parâmetros das fichas (None = ficha só traz o total)
FE_D=2.26834/1000; SIN=0.0461
REC={
 1: 300*85443*1.9125*0.587*FE_D - 300*85443*0.74*FE_D,
 2: 102*85443*0.74*FE_D - 102*85443*1.98/1000*SIN,
 3: 3645150*365*0.92*(0.587*FE_D*1000/80)/1000*0.30 + 3645150*365*0.08*(0.09111-0.587*FE_D*1000/80*0.70)/1000,
 4: 1174.59/3687*1000*252 - 1.38*72000*1000/1000*SIN,
 5: 2600 - 1.41*48824.4*54/1000*SIN,
 6: 5000*(74825*181.09e-6 - 74825*0.14/1000*SIN),
 7: 50*4*365/1000*100*(1000/0.15/10*1.64/1000 - SIN),
 8: 800*45000*(0.125*FE_D - 0.278/1000*SIN),
 9: 100000*6*365*0.80*42.77e-6 - 100000*6*365*(4/150)/1000*SIN,
 10: 126000*50*11*0.80*42.77e-6 - 1.871*66851*50/1000*SIN,
 11: (8164713*91.11+18134329*108.6+6538750*53.25)/1e6,
 12: 4485*2196.3*2.5*0.70*42.77e-6,
 13: 592973*SIN,
 14: 65000*(400-196)/1000*11.66*365/1000*SIN,
 15: 3200*13*(0.6513-0.5326),
 16: 15*12*84*(0.22*3.2-SIN),
 17: 2000000*0.02072 - 1513*1.8/1000*(2000000/70025),
 18: 1095000*(0.18*0.5*1*0.5*16/12*27*(1-0.5)*(1-0.1) - 0.18),
 19: 9000*1.089,
 20: (1.5e6*54*365/1000*0.6*0.6289*27 + 1.5e6*16*365/1000*0.005*44/28*273)/1000
     - (1.5e6*54*365/1000*0.6*0.08*27 + 1.5e6*16*365/1000*0.016*44/28*273)/1000
     - 1.5e6*150*365/1000*0.1/1000*SIN - 1.5e6*17.5/1000*0.3,
 21: (2190*0.6*0.634*27 + 360*0.019*44/28*273 + 50000*150*12/1000*SIN) - (2190*0.018*27 + 360*0.016*44/28*273 + 50000*150*12/1000*SIN*0.85),
 22: None,
}

# id, ficha, medida, setor, unidade, qtd_base, qtd_teto, capex_unit, capex_unidade, capex_incremental, vida_util, descricao_teto,
# indicador, tipo_indicador, regra_estoque, coef_base, coef_teto, base_origem, parametros, sobreposicao, fonte, obs
L=[]
def m(**k): L.append(k)
m(id=1,ficha=1,medida='Expansão da frota BRT (ônibus Euro VI)',setor='Transportes',unidade='ônibus articulado Euro VI',qb=300,qt=300,
  capex=2412684,capex_un='R$/veículo (2025; SMTR CO 01/2023 × IPCA)',capex_inc=2412684-1.9125*85443/72000*1120000,vida=13,
  teto='300 articulados = 100% do lote contratado no edital SMTR (frota total do BRT: 488 articulados)',
  ind='pendente',tipo='pendente',regra='Frota de articulados em sistema BRT/corredor segregado do município (fonte externa: BRTData/NTU/ANTP ou contratos locais). Sem BRT, medida não se aplica.',
  cb='',ct='',bases='nenhuma das bases do contrato',
  par='85.443 km/veículo·ano; articulado 0,74 L/km; Padron 0,587 L/km (1,704 km/L) a 72.000 km/ano; FE diesel B15 2,26834 kgCO2e/L; equivalência 1,9125 Padron por articulado (180/80 pax × 85% transferência); vkm Padron substituído 49.022.921/ano',
  sobre='No Scale-Up sobrepõe-se integralmente à eletrificação do BRT (−22.248 t/ano; Seção 5.1.2)',
  fonte='Tabela 2 (ordem 2); Tabela 4; Anexo II linha 2; Anexo III Ficha 01',
  obs='capex_incremental = articulado − CAPEX dos Padron equivalentes (1,9125 × 85.443/72.000 × R$ 1.120.000), derivado dos números da ficha; a ficha não o apresenta por veículo.')
m(id=2,ficha=6,medida='Eletrificação do BRT',setor='Transportes',unidade='ônibus articulado elétrico',qb=102,qt=488,
  capex=4439662.35,capex_un='R$/veículo (2025; ref. Prefeitura de São Paulo) + recarga R$ 727/ônibus·mês (2021)',capex_inc=4439662.35-2412684,vida=12,
  teto='488 articulados = 100% da frota de articulados do BRT (SMTR CO 01/2023)',
  ind='pendente',tipo='pendente',regra='Mesma frota de articulados BRT da medida 1 (fonte externa).',cb='',ct='',bases='nenhuma das bases do contrato',
  par='85.443 km/veículo·ano; diesel 0,74 L/km; elétrico 1,98 kWh/km; FE diesel B15 2,26834 kgCO2e/L; FE-SIN 0,0461 tCO2e/MWh',
  sobre='Scale-Up engloba os 300 articulados da medida 1',fonte='Tabela 2 (ordem 9); Tabela 4; Anexo II linha 9; Anexo III Ficha 06',obs='')
m(id=3,ficha=8,medida='Ampliação do BRS (faixas exclusivas)',setor='Transportes',unidade='km de faixa exclusiva',qb=100,qt=172.8,
  capex=362897.43,capex_un='R$/km (R$ 300.000 de 2022 × 1,21)',capex_inc=362897.43,vida=10,
  teto='172,8 km = 100% dos 72 novos corredores BRS planejados pela SMTR (230 km com os 56,8 km existentes)',
  ind='onibus',tipo='proxy',regra='km_BRS_local = onibus_local × (km do Rio ÷ onibus do Rio na mesma base SENATRAN). Proxy fraca: o abatimento depende da demanda (PKT) no corredor, não do km. Ideal: passageiros/dia em corredores de ônibus (pesquisa OD/operador).',
  cb='100 ÷ onibus_Rio',ct='172,8 ÷ onibus_Rio',bases='frota_municipios.csv (onibus)',
  par='Demanda 3.645.150 PKT/dia (média de 4 corredores BRS de 2013: 1.279.000 pax/dia × 11,4 km ÷ 4); 92% ônibus, 8% migração do automóvel; FE ônibus 1,33 kgCO2e/km ÷ 80 pax; −30% no FE por ganho de velocidade; FE automóvel 0,0911 kgCO2e/PKT',
  sobre='',fonte='Tabela 2 (ordem 8); Tabela 4; Anexo II linha 8; Anexo III Ficha 08',
  obs='A demanda usada é a média por corredor de 4 corredores existentes, atribuída a 100 km; o abatimento por km não tem lastro físico direto. Ocupação de 80 pax é a capacidade do Padron.')
m(id=4,ficha=16,medida='Eletrificação do SPPO (ônibus municipais)',setor='Transportes',unidade='ônibus urbano elétrico',qb=1000,qt=3966,
  capex=3913155,capex_un='R$/ônibus (2025; veículo + bateria + carregadores + garagem; Estudo PCRJ SPPO)',capex_inc=3913155-1948800,vida=15,
  teto='3.966 ônibus = 100% da frota patrimonial licenciada dos 4 consórcios do SPPO (SMTR Anexo I.1, jul/2025)',
  ind='onibus',tipo='proxy',regra='onibus_urbanos_local = onibus_local × f_urb, com f_urb calibrado no Rio = 3.966 ÷ onibus_Rio (a frota SENATRAN inclui fretamento, rodoviário e turismo). Ideal: frota do transporte coletivo municipal (ANTP/NTU, Pesquisa Nacional de Mobilidade Urbana).',
  cb='1.000 ÷ onibus_Rio',ct='3.966 ÷ onibus_Rio',bases='frota_municipios.csv (onibus)',
  par='72.000 km/ônibus·ano; elétrico 1,38 kWh/km; linha de base 1.174,59 tCO2e/dia para 3.687 ônibus × 252 dias úteis = 80,28 tCO2e/ônibus·ano; FE-SIN 0,0461',
  sobre='',fonte='Tabela 2 (ordem 16); Tabela 4; Anexo II linha 16; Anexo III Ficha 16',
  obs='Linha de base com 252 dias e projeto com 72.000 km/ano (assimetria reconhecida na ficha; com 365 dias a linha de base seria ~116,3 mil t).')
m(id=5,ficha=17,medida='Eletrificação do ônibus escolar',setor='Transportes',unidade='ônibus escolar elétrico',qb=54,qt=270,
  capex=221143419/54,capex_un='R$/ônibus (2025; veículo + bateria + recarga + garagem; total da ficha ÷ 54)',capex_inc=(221143419-117974146)/54,vida=15,
  teto='270 ônibus = 100% da frota do Programa Ônibus da Liberdade (SME-Rio)',
  ind='pendente',tipo='pendente',regra='Frota de transporte escolar sob gestão municipal (INEP/Censo Escolar — alunos transportados pelo poder público; FNDE — PNATE/Caminho da Escola). Não usar proporção populacional do Rio: municípios rurais têm frota escolar per capita muito maior.',
  cb='',ct='',bases='nenhuma das bases do contrato (micro_onibus + onibus não distinguem uso escolar)',
  par='48.824,4 km/veículo·ano; elétrico 1,41 kWh/km; linha de base 2.600 tCO2e/ano para 54 ônibus (48,15 t/ônibus·ano; Estudo PCRJ, sem memória do consumo); FE-SIN 0,0461',
  sobre='',fonte='Tabela 2 (ordem 17); Tabela 4; Anexo II linha 17; Anexo III Ficha 17',
  obs='CAPEX por ônibus escolar elétrico (R$ 4,10 mi) maior que o do ônibus urbano do SPPO (R$ 3,91 mi); a ficha não detalha.')
m(id=6,ficha=7,medida='Eletrificação de táxis',setor='Transportes',unidade='táxi elétrico',qb=5000,qt=34506,
  capex=159900,capex_un='R$/veículo (BYD Dolphin Plus, 2025/26)',capex_inc=159900-87524,vida=10,
  teto='34.506 táxis = teto legal de 1 táxi por 180 habitantes (LC municipal 288/2025) × 6.211.223 hab',
  ind='pop_urbana',tipo='proxy',regra='taxis_local = pop_urbana × táxis por habitante. O teto de 1/180 hab é lei do Rio; usar só como proxy provisória. Ideal: automóveis de categoria aluguel/táxi por município (SENATRAN por categoria ou cadastros municipais).',
  cb=5000/POP_RIO,ct=1/180,bases='base_municipal_preliminar.csv (populacao × pct_pop_urbana)',
  par='74.825 km/táxi·ano; GNV 12 km/m³ e 181,09 gCO2e/km (linha de base 13,55 t/táxi·ano); BEV 0,14 kWh/km (0,48 t/táxi·ano); FE-SIN 0,0461; ~70% da frota carioca usa GNV',
  sobre='Scale-Up dos eletropostos (medida 7) foi dimensionado para estes táxis',fonte='Tabela 2 (ordem 7); Tabela 4; Anexo II linha 7; Anexo III Ficha 07',
  obs='Fora da área com rede de GNV a linha de base seria gasolina/etanol e a rodagem tende a ser menor: o abatimento unitário precisa ser recalculado (parâmetro local).')
m(id=7,ficha=5,medida='Eletropostos públicos (Eletroposto Carioca)',setor='Transportes',unidade='ponto de recarga DC 50 kW',qb=100,qt=897,
  capex=135500,capex_un='R$/ponto (2025; carregador + elétrica + obra + licença)',capex_inc='',vida=10,
  teto='897 pontos = potência pública para 34.506 táxis elétricos pela regra IEA/AFIR de 1,3 kW por BEV (44.858 kW ÷ 50 kW)',
  ind='automoveis',tipo='proxy',regra='pontos_local = automoveis_local × (pontos do Rio ÷ automoveis do Rio). Regra física do relatório: pontos = BEV previstos × 1,3 kW ÷ 50 kW; exige hipótese de frota elétrica local em 2030 (parâmetro ainda sem fonte).',
  cb='100 ÷ automoveis_Rio',ct='897 ÷ automoveis_Rio',bases='frota_municipios.csv (automoveis)',
  par='50 kW × 4 h/dia × 365 = 73 MWh/ponto·ano; 0,15 kWh/km (BEV) e 10 km/L (combustão); FE gasolina C 1,64 kgCO2e/L; FE-SIN 0,0461',
  sobre='No Scale-Up, incremento (60.931 t/ano) é dupla contagem com táxis (Seção 5.1.2)',fonte='Tabela 2 (ordem 4); Tabela 4; Anexo II linha 4; Anexo III Ficha 05',
  obs='Abatimento só existe se houver frota elétrica usando o ponto; não somar ao abatimento de veículos elétricos da mesma frota.')
m(id=8,ficha=4,medida='Hubs logísticos com caminhões elétricos (Laneshift E-Truck Hubs)',setor='Transportes',unidade='VUC elétrico',qb=800,qt=6000,
  capex=299900,capex_un='R$/VUC elétrico (2025) + 111 carregadores DC a R$ 135.500 para 800 VUCs',capex_inc=299900-262800*1.1435,vida=10,
  teto='6.000 VUCs = 15 hubs públicos anunciados até 2028 (Prefeitura/C40 Laneshift), a 400 VUCs por hub',
  ind='caminhoes',tipo='proxy',regra='vuc_local = caminhoes_local × (VUCs do Rio ÷ caminhoes do Rio). Ideal: frota de caminhões leves/VUC (SENATRAN por tipo e PBT; camionetas e utilitários não estão na base do contrato).',
  cb='800 ÷ caminhoes_Rio',ct='6.000 ÷ caminhoes_Rio',bases='frota_municipios.csv (caminhoes)',
  par='45.000 km/VUC·ano (150 km/dia × 300 dias); diesel 0,125 L/km; elétrico 0,278 kWh/km; FE diesel B15 2,26834 kgCO2e/L; FE-SIN 0,0461',
  sobre='',fonte='Tabela 2 (ordem 6); Tabela 4; Anexo II linha 6; Anexo III Ficha 04',
  obs='Teto do Rio é meta de programa (hubs), não estoque de frota; a ficha dimensiona a infraestrutura pela energia da frota, não por hub.')
m(id=9,ficha=20,medida='Extensão do VLT',setor='Transportes',unidade='km de linha de VLT',qb=27.8,qt=27.8,
  capex=68092564,capex_un='R$/km (R$ 1,157 bi ÷ 28 km, 2016 × IPCA 1,64788)',capex_inc=68092564,vida=30,
  teto='27,8 km = 100% da expansão planejada até 2030 (mantida em 1,00x)',
  ind='pendente',tipo='pendente',regra='Projeto específico de local: km de VLT/metrô leve planejado no município (PlanMob, Novo PAC Mobilidade). Sem projeto, potencial zero.',cb='',ct='',bases='nenhuma das bases do contrato',
  par='100.000 pax/dia × 6 km × 365 = 219 mi PKT/ano; 80% transferidos de modos motorizados; FE base 42,77 gCO2e/PKT; VLT 4 kWh/km ÷ 150 pax; FE-SIN 0,0461',
  sobre='',fonte='Tabela 2 (ordem 20); Tabela 4; Anexo II linha 20; Anexo III Ficha 20',obs='Abatimento depende da demanda (PKT), não do km.')
m(id=10,ficha=21,medida='VLP elétrico guiado',setor='Transportes',unidade='km de corredor de VLP',qb=60.42,qt=60.42,
  capex=524449000/60.42,capex_un='R$/km (corredor R$ 336.196.308 + 50 VLPs R$ 188.252.692, ÷ 60,42 km)',capex_inc=524449000/60.42,vida=15,
  teto='60,4 km / 50 composições, mantido em 1,00x',
  ind='pendente',tipo='pendente',regra='Projeto específico de local (corredor de média capacidade planejado). Sem projeto, potencial zero.',cb='',ct='',bases='nenhuma das bases do contrato',
  par='50 VLPs × 66.851 vkm/ano; 1,871 kWh/vkm; 126.000 pax/veículo·ano × 11 km = 69,3 mi PKT/ano; 80% transferidos; FE base 42,77 gCO2e/PKT; FE-SIN 0,0461',
  sobre='Concorre fisicamente com o e-BRT nas calhas de BRT (Seção 5.2)',fonte='Tabela 2 (ordem 21); Tabela 4; Anexo III Ficha 21',
  obs='Por veículo: 41,66 t/VLP·ano. Demanda adotada (≈17.260 pax/dia) é quase o triplo da observada no corredor de referência (6.000 pax/dia), segundo a própria ficha.')
m(id=11,ficha=2,medida='Ciclovias (CicloRIO)',setor='Transportes',unidade='km de ciclovia',qb=1069,qt=1069,
  capex=400000,capex_un='R$/km (R$ 20 mi ÷ 50 km; Prefeitura do Rio)',capex_inc=400000,vida=20,
  teto='1.069 km = 100% da expansão líquida do Decreto Rio 52.132/2023 (mantida em 1,00x)',
  ind='pop_urbana',tipo='proxy',regra='km_local = pop_urbana × (1.069 km ÷ população do Rio). Ideal: rodar o modelo ITDP por faixa de porte/densidade, ou usar extensão viária urbana (OSM).',
  cb=1069/POP_RIO,ct=1069/POP_RIO,bases='base_municipal_preliminar.csv (populacao × pct_pop_urbana; densidade_hab_km2 como filtro)',
  par='32.837.792 PKT/ano transferidos (modelo ITDP): carro 8.164.713 (91,11 g/PKT), táxi 18.134.329 (108,6 g/PKT), moto 6.538.750 (53,25 g/PKT)',
  sobre='',fonte='Tabela 2 (ordem 3); Tabela 4; Anexo II linha 3; Anexo III Ficha 02',
  obs='55% do PKT transferido vem de táxi, o que reflete a parametrização do Rio; em outras cidades a composição muda.')
m(id=12,ficha=19,medida='Bicicletas compartilhadas (BikeRIO)',setor='Transportes',unidade='bicicleta compartilhada',qb=4485,qt=4485,
  capex=9327.77,capex_un='R$/bicicleta (2025; US$ 1.810 de 2014)',capex_inc=9327.77,vida=10,
  teto='4.485 bicicletas, mantido em 1,00x (o Anexo II nota que o saldo até a meta de 10.000 seria ~3.300)',
  ind='pop_urbana',tipo='proxy',regra='bicicletas_local = pop_urbana × (4.485 ÷ população do Rio), restrito a arquétipos densos. Ideal: sistemas existentes/planejados (Tembici e outros).',
  cb=4485/POP_RIO,ct=4485/POP_RIO,bases='base_municipal_preliminar.csv (populacao × pct_pop_urbana; densidade_hab_km2)',
  par='2.196,3 viagens/bicicleta·ano × 2,5 km; 70% substituem modo motorizado; FE base 42,77 gCO2e/PKT',
  sobre='',fonte='Tabela 2 (ordem 19); Tabela 4; Anexo II linha 19; Anexo III Ficha 19',obs='')
m(id=13,ficha=12,medida='Geração fotovoltaica distribuída (Solário Carioca)',setor='Energia estacionária',unidade='MWp instalado',qb=414,qt=1656,
  capex=4100000*1.14345,capex_un='R$/MWp (R$ 4.100/kW de dez/2022, EPE PDE 2034, × IPCA 1,14345)',capex_inc=4100000*1.14345,vida=25,
  teto='1.656 MWp = 2.371.893 MWh/ano = 100% do consumo elétrico das edificações públicas municipais',
  ind='populacao',tipo='proxy',regra='MWp_local = consumo elétrico do poder público municipal ÷ produtividade FV local. Proxy provisória: populacao × (MWp do Rio ÷ população do Rio). Ideal: consumo da classe poder público por município (distribuidoras/ANEEL) ou despesa com energia (Siconfi) e produtividade do Atlas Solarimétrico.',
  cb=414/POP_RIO,ct=1656/POP_RIO,bases='base_municipal_preliminar.csv (populacao)',
  par='592.973 MWh/ano para 414 MWp (1.432 MWh/MWp·ano; fator de capacidade 16,35%); FE-SIN 0,0461 tCO2e/MWh (abatimento = 0,0461 t/MWh gerado)',
  sobre='',fonte='Tabela 2 (ordem 1); Tabela 4; Anexo II linha 1; Anexo III Ficha 12',
  obs='A produtividade (MWh/MWp) varia por região: usar abatimento por MWh (0,0461) × produtividade local.')
m(id=14,ficha=3,medida='Iluminação pública LED',setor='Energia estacionária',unidade='luminária (ponto de IP convertido)',qb=65000,qt=80000,
  capex=3846.98,capex_un='R$/luminária (R$ 1,8 bi ÷ 467.900 luminárias)',capex_inc=3846.98,vida=20,
  teto='80.000 pontos = saldo do parque fora da PPP Smart Luz (457 mil luminárias LED já instaladas)',
  ind='pop_urbana',tipo='proxy',regra='pontos_não_LED_local = pop_urbana × pontos de IP por habitante × (1 − fração já LED). Do relatório: 537 mil pontos no Rio (457 mil + 80 mil) = 0,0865 ponto/hab; fração já LED no Rio = 85,1%. A fração LED local não tem fonte nas bases (ANEEL/Procel Reluz).',
  cb=65000/POP_RIO,ct=80000/POP_RIO,bases='base_municipal_preliminar.csv (populacao × pct_pop_urbana)',
  par='Vapor de sódio 400 W → LED 196 W; 11,66 h/dia; 868,2 kWh/luminária·ano economizados; FE-SIN 0,0461',
  sobre='',fonte='Tabela 2 (ordem 5); Tabela 4; Anexo II linha 5; Anexo III Ficha 03',
  obs='O teto do Rio é baixo porque o parque já é LED; em municípios sem conversão o teto é o parque inteiro (até 0,0865 ponto/hab pelo padrão do Rio).')
m(id=15,ficha=22,medida='Backup a gás natural em data centers',setor='Energia estacionária',unidade='MW de backup',qb=3200,qt=3200,
  capex=8047313,capex_un='R$/MW (CAPEX + OPEX fixo do gerador a GN; NREL 2019 × câmbio × IPCA)',capex_inc=8047313-6901788,vida=30,
  teto='3.200 MW = toda a capacidade projetada (Rio AI City), mantido em 1,00x',
  ind='pendente',tipo='pendente',regra='Capacidade (MW) de data centers hyperscale existentes/projetados no município (MME/ONS — pedidos de acesso; cadastros setoriais).',cb='',ct='',bases='nenhuma das bases do contrato',
  par='13 h/ano de operação (41.600 MWh/ano); FE diesel B15 0,6513 e GN 0,5326 tCO2e/MWh (EPE IT 11/2022); 287 L/MWh e 272 Nm³/MWh',
  sobre='',fonte='Tabela 2 (ordem 22); Tabela 4; Anexo III Ficha 22',obs='Por MWh de backup: 0,1187 tCO2e/MWh.')
m(id=16,ficha=9,medida='Shore power (energia em terra para navios)',setor='Energia estacionária',unidade='escala de navio de cruzeiro atendida',qb=84,qt=121,
  capex=20000000,capex_un='R$/berço (subestação; não é por escala)',capex_inc=20000000,vida=20,
  teto='121 escalas/ano = 100% da temporada de cruzeiros no Porto do Rio (PortosRio 2024)',
  ind='pendente',tipo='pendente',regra='Escalas de cruzeiro por porto/município (ANTAQ — Estatístico Aquaviário; CLIA Brasil). Só municípios portuários.',cb='',ct='',bases='nenhuma das bases do contrato',
  par='15 MW × 12 h = 180 MWh/escala; MGO 0,22 t/MWh × 3,2 tCO2e/t = 0,704 tCO2e/MWh; FE-SIN 0,0461; abatimento 0,6579 tCO2e/MWh',
  sobre='',fonte='Tabela 2 (ordem 11); Tabela 4; Anexo II linha 11; Anexo III Ficha 09',obs='')
m(id=17,ficha=11,medida='Compressão portátil de purgas de gás (Purga Zero)',setor='Energia estacionária',unidade='Nm³ de gás natural recuperado por ano',qb=2000000,qt=6665716,
  capex=1416000*5.16/2000000,capex_un='R$ por Nm³/ano de capacidade (compressor R$ 7.307 mil ÷ 2 mi Nm³/ano)',capex_inc=1416000*5.16/2000000,vida=15,
  teto='6.665.716 Nm³/ano = volume equivalente a 100% das emissões fugitivas de óleo e gás do inventário do IPP (137.861 tCO2e/ano)',
  ind='pendente',tipo='pendente',regra='Volume de gás purgado em manutenções da rede de distribuição: proporcional à extensão da rede de gás canalizado por município (concessionárias/ABEGÁS/agências estaduais). Sem rede, potencial zero.',cb='',ct='',bases='nenhuma das bases do contrato (seeg_municipios.csv não separa fugitivas)',
  par='FE purga 0,02072 tCO2e/Nm³ (caso Geogas: 1.451 tCO2e ÷ 70.025 m³); emissão do compressor 77,8 tCO2e/ano',
  sobre='',fonte='Tabela 2 (ordem 10); Tabela 4; Anexo II linha 10; Anexo III Ficha 11',
  obs='Teto do Rio é limite superior teórico (inclui vazamentos contínuos não tratados pela tecnologia) e mistura GWP AR5 (inventário) com AR6 (ficha), conforme ressalva do Anexo II.')
m(id=18,ficha=13,medida='Tratamento de resíduos com recuperação energética (Lixo Zero UTM + WTE)',setor='Resíduos',unidade='t de RSU tratada por ano',qb=1095000,qt=3285000,
  capex=5e9/1095000,capex_un='R$ por t/ano de capacidade (R$ 5 bi ÷ 1.095.000 t/ano; = R$ 1,667 mi por t/dia)',capex_inc=5e9/1095000,vida=30,
  teto='3.285.000 t/ano (9.000 t/dia) = 100% do RSU coletado pela Comlurb',
  ind='rsu_coletado_t_ano',tipo='derivado',regra='rsu_coletado = populacao × pct_lixo_coletado/100 × geração per capita × 365. No Rio: 9.000 t/dia ÷ 6,158 mi hab com coleta = 1,46 kg/hab·dia (inclui lixo público). Para os demais, per capita por município (SNIS/SINISA) ou faixa de porte; valor nacional de referência a confirmar pelo agente DADOS.',
  cb=1095000/RSU_RIO,ct=1.0,bases='base_municipal_preliminar.csv (populacao, pct_lixo_coletado) + per capita externo',
  par='Linha de base 0,729 tCO2e/t (DOC 0,18; DOCf 0,5; MCF 1; F 0,5; captura 50%; OX 0,1; GWP 27); projeto 0,18 tCO2e/t; líquido 0,549 tCO2e/t; 0,6 MWh/t',
  sobre='Scale-Up engloba as 9.000 t/ano da biometanização (−9.801 t/ano)',fonte='Tabela 2 (ordem 12); Tabela 4; Anexo II linha 12; Anexo III Ficha 13',
  obs='Fator calculado para aterro sanitário com 50% de captura; em lixão/aterro controlado sem captura a linha de base muda (MCF menor, captura zero). Método de compromisso de metano: não é comparável diretamente ao inventário anual (FOD) do SEEG.')
m(id=19,ficha=10,medida='Biometanização de resíduos de grandes geradores',setor='Resíduos',unidade='t de resíduo orgânico tratada por ano',qb=9000,qt=116162,
  capex=65313329/9000,capex_un='R$ por t/ano de capacidade (planta completa R$ 65.313.329 ÷ 9.000 t/ano)',capex_inc=65313329/9000,vida=20,
  teto='116.162 t/ano = quantidade que geraria os 126.500 tCO2e/ano da Meta MCR1.2 do PDS (teto derivado de meta de emissões, não de estoque de resíduos)',
  ind='rsu_coletado_t_ano',tipo='proxy',regra='organicos_local = rsu_coletado × fração. No Rio, o teto equivale a 3,54% do RSU coletado e a base a 0,27%. Ideal: orgânicos de grandes geradores (cadastro municipal; PIB de serviços como proxy).',
  cb=9000/RSU_RIO,ct=116162/RSU_RIO,bases='mesmas da medida 18',
  par='FE aterro 1,089 tCO2e/t de orgânico (AMS-III.F; DOC 0,15; MCF 1; OX 0,1; k 0,40; GWP 27; sem captura); 93,3 kWh/t',
  sobre='Escala base sobrepõe-se ao Lixo Zero no Scale-Up',fonte='Tabela 2 (ordem 15); Tabela 4; Anexo II linha 15; Anexo III Ficha 10',
  obs='Premissa de captura de biogás (0%) difere da Ficha 13 (50%); harmonizado, o fator cairia para ~0,54 t/t (ressalva do Anexo II).')
m(id=20,ficha=14,medida='Universalização do esgotamento sanitário',setor='Saneamento',unidade='habitante atendido',qb=1500000,qt=2161506,
  capex=1940*1.55,capex_un='R$/hab (R$ 1.940 de 2017 × 1,55; Trata Brasil/KPMG)',capex_inc=1940*1.55,vida=30,
  teto='2.161.506 hab = 34,8% da população, apresentados como fora da rede coletora com ETE no Censo 2022',
  ind='pop_sem_rede_esgoto',tipo='derivado',regra='Provisório: populacao × (1 − pct_esgoto_rede/100), que inclui fossa séptica. Correto para o fator da ficha: população em fossa rudimentar, vala, rio/lago/mar ou outra forma (Censo 2022, tipo de esgotamento por município). Não aplicar o fator à população com coleta e sem tratamento (ver relatório, seção 4).',
  cb='',ct=1.0,bases='base_municipal_preliminar.csv (populacao, pct_esgoto_rede); ideal: Censo 2022 por tipo de esgotamento (censo_pib_oficial.csv, se trouxer o detalhe)',
  par='150 L/hab·dia; 54 gDBO/hab·dia; 16 gN/hab·dia; Bo 0,6; MCF base 0,6289; EF N2O base 0,005; projeto UASB MCF 0,08 e EF N2O 0,016; lodo 17,5 kg/hab·ano × 0,3 tCO2e/t; linha de base 0,2133 e projeto 0,0711 tCO2e/hab·ano',
  sobre='No Scale-Up sobrepõe-se ao vetor de saneamento do Morar Carioca (−227.252 t/ano)',fonte='Tabela 2 (ordem 13); Tabela 4; Anexo II linha 13; Anexo III Ficha 14',
  obs='A quantidade do Rio (1,5 mi e 2,16 mi hab) não é compatível com o Censo 2022 na base do estudo (5,1% sem rede = ~317 mil hab). No Rio, usar a quantidade da Tabela 2 só para o critério de aceite 1 e registrar a divergência.')
m(id=21,ficha=18,medida='Urbanização de assentamentos precários (Morar Carioca)',setor='Saneamento e habitação',unidade='domicílio urbanizado',qb=50000,qt=519030,
  capex=18474,capex_un='R$/domicílio (Praça Seca: R$ 70,2 mi ÷ 3.801 domicílios)',capex_inc=18474,vida=25,
  teto='519.030 domicílios = 100% dos domicílios ocupados nas 813 favelas e comunidades urbanas (Censo 2022)',
  ind='pendente',tipo='pendente',regra='Domicílios particulares permanentes ocupados em favelas e comunidades urbanas por município (Censo 2022, SIDRA 9883/9884/9890). Fonte nacional existe; falta o agente DADOS baixar.',cb='',ct='',bases='nenhuma das bases do contrato',
  par='Esgoto: 120 gDBO/dom·dia; 15 m³/dom·mês; 40 gN/m³; MCF 0,634; EF N2O 0,019 → 0,4378 t/dom·ano; eletricidade: 150 kWh/mês −15% → 0,0124 t/dom·ano; 2,69 moradores/domicílio',
  sobre='97,2% do abatimento é esgoto e sobrepõe-se à medida 20',fonte='Tabela 2 (ordem 18); Tabela 4; Seção 3.1.4; Anexo II linha 18; Anexo III Ficha 18',
  obs='Para evitar dupla contagem com a medida 20, somar só o vetor elétrico (0,0124 t/dom·ano) quando o município também recebe a medida 20.')
m(id=22,ficha=15,medida='Reflorestamento de Mata Atlântica (Refloresta Rio)',setor='Soluções baseadas na natureza',unidade='hectare efetivo restaurado',qb=1200,qt=8000,
  capex=38900*1.1,capex_un='R$/ha efetivo (R$ 38.900/ha plantado × 1,10 de replantio)',capex_inc=38900*1.1,vida=25,
  teto='8.000 ha efetivos = capacidade dos viveiros municipais (2 mi mudas/ano × 10 anos); alcançável até 2030: ~4.545 ha',
  ind='pendente',tipo='pendente',regra='Área passível de restauração por município (MapBiomas — pastagem degradada/vegetação secundária; passivo de APP e reserva legal). O fator de remoção vale para Mata Atlântica; outros biomas exigem outro fator.',cb='',ct='',bases='nenhuma das bases do contrato (emis_mut do SEEG é fluxo, não área)',
  par='10,34 tCO2e/ha·ano (premissa da memória Way Carbon; a ficha não traz a curva de crescimento); 2.000 mudas/ha; 10% de replantio',
  sobre='Ajuste de horizonte no Scale-Up: −35.706 t/ano (Seção 5.1.2)',fonte='Tabela 2 (ordem 14); Tabela 4; Anexo II linha 14; Anexo III Ficha 15',
  obs='Abatimento não reconstruível pela ficha (valor total é premissa). O teto do Rio vem da capacidade de viveiros, não da área disponível.')

cols=['id','medida','unidade_fisica','qtd_escala_base_rio','qtd_teto_scaleup_rio','abatimento_unitario_t_por_unidade','mac_r_por_t','capex_unitario',
 'indicador_estoque_local','fonte','status','setor','ficha_anexo3','abat_base_tabela2_t','abat_scaleup_tabela4_t','multiplicador_scaleup',
 'abat_reconstruido_pela_ficha_t','desvio_reconstrucao_pct','abat_unit_x_qtd_base_t','capex_unidade_e_base','capex_incremental_unitario','vida_util_anos',
 'descricao_teto_rio','tipo_indicador','regra_estoque_local','coef_base_por_unidade_de_estoque','coef_teto_por_unidade_de_estoque','bases_usadas',
 'parametros_chave','sobreposicoes','observacoes']
def num(x,n=6):
    if x=='' or x is None: return ''
    if isinstance(x,str): return x
    return repr(round(x,n)) if isinstance(x,float) else x
rows=[]; ok=True
for k in sorted(L,key=lambda d:d['id']):
    i=k['id']; ab,mac=T2[i]; u=ab/k['qb']; rec=REC[i]
    dev='' if rec is None else (rec-ab)/ab*100
    fecha = rec is not None and abs(dev)<=1
    st_calc = 'abatimento unitário reconstruído pela ficha e fecha com a Tabela 2' if fecha else ('abatimento unitário = Tabela 2 ÷ quantidade; ficha não permite reconstrução independente' if rec is None else 'NÃO fecha com a Tabela 2')
    st_ind = {'pendente':'indicador de estoque local pendente','proxy':'indicador de estoque local provisório (proxy)','derivado':'indicador de estoque local provisório (derivado das bases)'}[k['tipo']]
    assert abs(u*k['qb']-ab)<1e-6
    rows.append([i,k['medida'],k['unidade'],k['qb'],k['qt'],num(u,8),mac,num(k['capex'],2),k['ind'],k['fonte'],st_calc+'; '+st_ind,k['setor'],k['ficha'],
      ab,T4[i],num(T4[i]/ab,4),'' if rec is None else round(rec,1),'' if rec is None else round(dev,3),round(u*k['qb'],1),k['capex_un'],num(k['capex_inc'],2),k['vida'],
      k['teto'],k['tipo'],k['regra'],num(k['cb'],8),num(k['ct'],8),k['bases'],k['par'],k['sobre'],k['obs']])
    print(f"{i:2d} u={u:12.6f} rec={'' if rec is None else round(rec,1)} T2={ab} dev={'' if rec is None else round(dev,3)}% | M_qtd={k['qt']/k['qb']:.4f} M_abat={T4[i]/ab:.4f} u*teto={u*k['qt']:.0f} T4={T4[i]}")
with open(os.path.join(AQUI,'medidas_unitarias.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(cols); w.writerows(rows)
print('soma T2',sum(v[0] for v in T2.values()),'soma T4',sum(T4.values()))
