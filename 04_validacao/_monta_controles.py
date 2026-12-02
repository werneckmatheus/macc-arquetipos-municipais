"""Monta controles.csv e correspondencia_medidas.csv a partir dos valores lidos nas fontes (dez/2026).
Todos os números foram transcritos das fontes indicadas em fonte_url (leitura por extração automática do texto dos PDFs);
nada foi estimado. Campos vazios = não encontrado na fonte."""
import pandas as pd
from pathlib import Path
P = Path(__file__).resolve().parent

U = dict(
 for_plano='https://americadosul.iclei.org/wp-content/uploads/sites/19/2021/06/20-fortaleza-acaoclimat-digital-copy-1.pdf',
 for_inv18='https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/4_Inventario_de_Emissoes_de_GEE_2018_R-C40_1.pdf',
 for_inv20='https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/5_Inventario_de_Emissoes_de_GEE_2020_R-C40_1.pdf',
 rec_inv='https://americadosul.iclei.org/wp-content/uploads/sites/19/2020/12/10-recife-inventarioogee-iclei.pdf',
 rec_plano='https://americadosul.iclei.org/wp-content/uploads/sites/19/2020/12/plac-recife-digital-v5.pdf',
 st='https://serratalhada.pe.gov.br/site/wp-content/uploads/2023/08/Plano-Local-de-Acao-Climatica-de-Serra-Talhada-SITE-1.pdf',
 sp='https://prefeitura.sp.gov.br/documents/d/meio_ambiente/sintese-do-inventario-gpc-2023-final-em-2026-07-07-1-pdf',
 cwb='https://mid.curitiba.pr.gov.br/2025/00461419.pdf',
 ext='https://www.extrema.mg.gov.br/wp-content/uploads/2023/03/Programa_Extrema-_no_Clima_v2.pdf')
MUN = {2304400:('Fortaleza','CE','A1','controle'), 2611606:('Recife','PE','A1','controle'), 2613909:('Serra Talhada','PE','A3','controle'),
       3550308:('São Paulo','SP','A1','reserva'), 4106902:('Curitiba','PR','A1','reserva'), 3125101:('Extrema','MG','A2','reserva')}
rows = []
def inv(cod, setor, valor, ano, url, gwp='', nivel='', ref=0, sub='', obs=''):
    rows.append(dict(codigo_ibge=cod, setor=setor, subsetor=sub, tipo_linha='inventario', emissoes_inventario_t=valor, ano=ano,
                     referencia=ref, gwp=gwp, nivel_gpc=nivel, fonte_url=url, observacao=obs))
def pot(cod, setor, acao, valor, ano_alvo, url, cod_acao='', tipo='redução', cenario='', ano_base='', obs=''):
    rows.append(dict(codigo_ibge=cod, setor=setor, tipo_linha='potencial', codigo_acao=cod_acao, acao_plano=acao, potencial_plano_t=valor,
                     ano=ano_base, ano_alvo=ano_alvo, cenario=cenario, tipo_potencial=tipo, fonte_url=url, observacao=obs))

# ---------------- Fortaleza ----------------
F = 2304400
o14 = 'Tabela 2 e Anexo III do Plano Local de Ação Climática; GWP não informado no plano.'
inv(F,'Energia estacionária',841818,2014,U['for_plano'],nivel='GPC',obs=o14)
inv(F,'Transportes',2588550,2014,U['for_plano'],nivel='GPC',obs=o14+' A Tabela 2 traz 2.588.910 e o Anexo III 2.588.550; adotado o do Anexo III, que fecha com o total (com IPPU de 8.360).')
inv(F,'Resíduos sólidos',1642192,2014,U['for_plano'],nivel='GPC',obs=o14)
inv(F,'Efluentes',58594,2014,U['for_plano'],nivel='GPC',obs=o14+' Valor muito abaixo dos inventários de 2018/2020 (mudança de método).')
inv(F,'Resíduos (total)',1700786,2014,U['for_plano'],nivel='GPC',obs=o14)
inv(F,'Total',5139514,2014,U['for_plano'],nivel='GPC',obs=o14)
o18 = '4º inventário (Tabela 4).'
inv(F,'Energia estacionária',807866,2018,U['for_inv18'],'AR5','BASIC',1,obs=o18)
inv(F,'Transportes',2064569,2018,U['for_inv18'],'AR5','BASIC',1,obs=o18)
inv(F,'Resíduos sólidos',702865,2018,U['for_inv18'],'AR5','BASIC',1,obs=o18)
inv(F,'Efluentes',518401,2018,U['for_inv18'],'AR5','BASIC',1,obs=o18)
inv(F,'Resíduos (total)',1221283,2018,U['for_inv18'],'AR5','BASIC',1,obs=o18+' Soma dos subsetores = 1.221.266; diferença de 17 t (resíduo disposto fora da cidade).')
inv(F,'Total',4093718,2018,U['for_inv18'],'AR5','BASIC',1,obs=o18)
o20 = '5º inventário (Quadro 6); ano de pandemia. AR5 inferido dos GWP listados (CH4=28, N2O=265).'
inv(F,'Energia estacionária',675062,2020,U['for_inv20'],'AR5','BASIC',obs=o20)
inv(F,'Transportes',1613674,2020,U['for_inv20'],'AR5','BASIC',obs=o20)
inv(F,'Resíduos sólidos',824623,2020,U['for_inv20'],'AR5','BASIC',obs=o20+' Anexo 2 traz 824.018.')
inv(F,'Efluentes',526906,2020,U['for_inv20'],'AR5','BASIC',obs=o20)
inv(F,'Resíduos (total)',1350924,2020,U['for_inv20'],'AR5','BASIC',obs=o20+' Soma dos subsetores = 1.351.529 (inconsistência da fonte).')
inv(F,'Total',3639660,2020,U['for_inv20'],'AR5','BASIC',obs=o20)
# Tabela 3 do plano: contribuição de cada ação para o cenário ambicioso (mil tCO2e) -> tCO2e
T3 = [('A','Energia estacionária','Garantia de Suprimento de Eletricidade 100% Renovável',224,615,670,'redução'),
 ('B','Energia estacionária','Meta de Eficiência Energética',72,117,346,'redução'),
 ('C','Energia estacionária','Neutralizar as emissões de GEE dos combustíveis fósseis',121,282,552,'redução'),
 ('D','Energia estacionária','Evolução Tecnológica – Equip. Elétricos',63,122,233,'redução'),
 ('E','Energia estacionária','Aumento de Biodiesel no Diesel – Estacionária',2,3,3,'redução'),
 ('F','Resíduos sólidos','Aproveitamento Energético/Queima de CH4 – Resíduos Sólidos',805,1673,1626,'redução'),
 ('G','Resíduos sólidos','Evitar Resíduos em Aterro',82,161,189,'redução'),
 ('H','Efluentes','Aproveitamento Energético/Queima de CH4 – ETEs',30,212,420,'redução'),
 ('I','Efluentes','Política de Compensação – Efluentes',130,155,46,'compensação'),
 ('J','Resíduos sólidos','Política de Compensação – Resíduos',274,None,None,'compensação'),
 ('K','Transportes','BRT',38,40,44,'redução'),
 ('L','Transportes','Faixas Exclusivas de Ônibus',287,301,331,'redução'),
 ('M','Transportes','Expansão do Metrô',14,18,22,'redução'),
 ('N','Transportes','Expansão da rede cicloviária',5,16,27,'redução'),
 ('O','Transportes','Evolução da Frota Elétrica e Híbrida na Matriz de Transportes',59,153,217,'redução'),
 ('P','Transportes','Eletricidade 100% Renovável – Setor de Transportes',4,22,31,'redução'),
 ('Q','Transportes','Aumento de Biodiesel no Diesel – Transporte',61,80,105,'redução'),
 ('R','Transportes','Eficiência Energética – Mobilidade Urbana',108,230,385,'redução'),
 ('S','Transportes','Eficiência Energética – Transporte Aeroviário',128,295,563,'redução'),
 ('T','Transportes','Política de Compensação – Mobilidade Urbana',611,1379,2675,'compensação'),
 ('U','Transportes','Política de Compensação – Aeroviário',236,561,1092,'compensação')]
for c,s,a,v30,v40,v50,t in T3:
    for alvo,v in ((2030,v30),(2040,v40),(2050,v50)):
        pot(F,s,a,None if v is None else v*1000,alvo,U['for_plano'],c,t,'ambicioso',2014,
            'Tabela 3 do plano (mil tCO2e, convertida para t); redução em relação ao cenário BAU do ano-alvo.'+(' Sem valor na fonte ("-").' if v is None else ''))

# ---------------- Recife ----------------
R = 2611606
orc = 'Inventário 2017 (Tabelas 4 e 5), valor total do setor; GWP AR4 (CH4=25, N2O=298).'
inv(R,'Energia estacionária',625569,2017,U['rec_inv'],'AR4','BASIC',1,obs=orc+' Coluna BASIC: 617.941. O gráfico do PLAC troca os rótulos de energia e transporte.')
inv(R,'Transportes',1738933,2017,U['rec_inv'],'AR4','BASIC',1,obs=orc+' Coluna BASIC: 1.074.300 (o total inclui parcela fora do BASIC).')
inv(R,'Resíduos sólidos',407266,2017,U['rec_inv'],'AR4','BASIC',1,obs=orc)
inv(R,'Efluentes',271840,2017,U['rec_inv'],'AR4','BASIC',1,obs=orc+' O texto da fonte cita 271.001.')
inv(R,'Resíduos (total)',679106,2017,U['rec_inv'],'AR4','BASIC',1,obs=orc)
inv(R,'Total',3043608,2017,U['rec_inv'],'AR4','BASIC',1,obs=orc+' Total BASIC: 2.371.348.')
orp = 'PLAC Recife, tabela de metas do eixo; "redução até 2050, em relação ao total emitido pelo setor em 2017". Valor por meta, não por ação.'
for c,s,a,v,t,o in [
 ('E-M1','Energia estacionária','Meta 1: eletricidade 100% renovável até 2037 (ações E.1–E.3)',650000,'redução',''),
 ('E-M2','Energia estacionária','Meta 2: neutralizar combustíveis fósseis estacionários (ações E.4–E.5)',512000,'redução',' 517 mil com maior teor de biodiesel.'),
 ('E-M3','Energia estacionária','Meta 3: reduzir o consumo de energia em 20% frente ao BAU (ações E.6–E.8)',145700,'redução',' 329,7 mil com novas tecnologias.'),
 ('S-M1','Resíduos sólidos','Meta 1: reduzir a disposição em aterro em até 50% (ações S.1–S.2)',141000,'redução',''),
 ('S-M2','Resíduos sólidos','Meta 2: tratamento de resíduos sem emissões (ações S.3–S.4)',434900,'redução',''),
 ('S-M3','Efluentes','Meta 3: tratamento de efluentes sem emissões (ações S.5–S.6)',289000,'redução',''),
 ('M-M1','Transportes','Meta 1: transporte individual com no máximo 20% das viagens (ações M.1–M.4)',203000,'redução',''),
 ('M-M2','Transportes','Meta 2: frota de transporte público 100% elétrica (ação M.5)',115000,'redução',' Nota da fonte cita "1177 mil" (provável erro de digitação).'),
 ('M-M3','Transportes','Meta 3: compensar as emissões residuais (ação M.6)',2408000,'compensação','')]:
    pot(R,s,a,v,2050,U['rec_plano'],c,t,'ambicioso',2017,orp+o)

# ---------------- Serra Talhada ----------------
S = 2613909
ost = 'Plano Local de Ação Climática (Tabela 4), ano-base 2019; GWP e nível GPC não informados; AFOLU não estimado.'
inv(S,'Energia estacionária',30292.46,2019,U['st'],'','GPC',1,obs=ost+' Tabela 2 da mesma fonte soma 27.887,78.')
inv(S,'Transportes',56010.08,2019,U['st'],'','GPC',1,obs=ost+' Tabela 3 da mesma fonte soma 55.507,39.')
inv(S,'Resíduos sólidos',6135.69,2019,U['st'],'','GPC',1,sub='Aterramento',obs=ost)
inv(S,'Resíduos sólidos',671.32,2019,U['st'],'','GPC',1,sub='Incineração',obs=ost)
inv(S,'Efluentes',2772.67,2019,U['st'],'','GPC',1,sub='Linha "Coleta" da Tabela 4',
    obs=ost+' PROVISÓRIO: a tabela rotula a linha como "Coleta"; atribuída a efluentes porque equivale a 29% do setor, a fatia de efluentes domésticos no Gráfico 5. Confirmar no PDF.')
inv(S,'Resíduos (total)',9579.68,2019,U['st'],'','GPC',1,obs=ost)
inv(S,'Total',95882.22,2019,U['st'],'','GPC',1,obs=ost)
pot(S,'Energia estacionária','Modernização do Parque de Iluminação Pública (ação já realizada)',156.23,'',U['st'],'5.1','redução','', 2019,
    'Seção 5.1: redução estimada de 156,23 tCO2e/ano. As demais metas do plano estão só em % (sem tCO2e).')

# ---------------- Reservas (só inventário) ----------------
osp = 'Síntese do inventário GPC 2023; energia e transporte: escopos 1+2; resíduos: escopos 1+3.'
inv(3550308,'Energia estacionária',2761652,2023,U['sp'],'AR5','BASIC',1,obs=osp)
inv(3550308,'Transportes',7262733,2023,U['sp'],'AR5','BASIC',1,obs=osp)
inv(3550308,'Resíduos (total)',1238646,2023,U['sp'],'AR5','BASIC',1,obs=osp+' Divisão sólidos/efluentes não extraída.')
inv(3550308,'Total',11263031,2023,U['sp'],'AR5','BASIC',1,obs=osp)
ocw = 'Inventário de Curitiba 2017–2020 (Quadro 4), CIRIS 2.5; transporte por venda de combustíveis; resíduos por compromisso de metano.'
for ano,e,t,r_,tot,ref in [(2019,905579,2124954,400204,3430736,1),(2020,899752,1904888,359951,3164591,0)]:
    inv(4106902,'Energia estacionária',e,ano,U['cwb'],'AR5','BASIC',ref,obs=ocw)
    inv(4106902,'Transportes',t,ano,U['cwb'],'AR5','BASIC',ref,obs=ocw)
    inv(4106902,'Resíduos (total)',r_,ano,U['cwb'],'AR5','BASIC',ref,obs=ocw+' Divisão sólidos/efluentes não extraída.')
    inv(4106902,'Total',tot,ano,U['cwb'],'AR5','BASIC',ref,obs=ocw)
inv(3125101,'Total',131931.01,2014,U['ext'],'','BASIC',1,obs='Programa Extrema no Clima: só o total do inventário de 2014 aparece; emissões por setor não constam no documento; GWP não informado.')

d = pd.DataFrame(rows)
d['municipio'] = d.codigo_ibge.map(lambda c: MUN[c][0]); d['uf'] = d.codigo_ibge.map(lambda c: MUN[c][1])
d['arquetipo'] = d.codigo_ibge.map(lambda c: MUN[c][2]); d['papel'] = d.codigo_ibge.map(lambda c: MUN[c][3])
d['unidade'] = 'tCO2e/ano'
d['status'] = d.observacao.str.contains('PROVISÓRIO').map({True:'provisório', False:'transcrito da fonte (extração automática do PDF; conferir página)'})
cols = ['codigo_ibge','municipio','setor','emissoes_inventario_t','ano','potencial_plano_t','fonte_url',
        'uf','arquetipo','papel','tipo_linha','subsetor','referencia','gwp','nivel_gpc',
        'codigo_acao','acao_plano','ano_alvo','cenario','tipo_potencial','unidade','status','observacao']
d = d.reindex(columns=cols)
for c in ('ano','ano_alvo','referencia'): d[c] = pd.to_numeric(d[c], errors='coerce').astype('Int64')
d.to_csv(P/'controles.csv', index=False, encoding='utf-8-sig')

# Correspondência entre ações dos planos e medidas do modelo (ids 1-22). Julgamento do agente VALIDACAO, não de especialista.
C = [(F,'BRT','K','1;2','boa'),(F,'Faixas exclusivas de ônibus','L','3','boa'),(F,'Trilhos urbanos (metrô x VLT/VLP)','M','9;10','fraca'),
     (F,'Rede cicloviária','N','11;12','boa'),(F,'Eletrificação da frota','O','4;5;6;7;8','média'),
     (F,'Eletricidade renovável x FV distribuída','A','13','fraca'),(F,'Eficiência energética x iluminação LED','B','14','fraca'),
     (F,'Resíduos sólidos (metano de aterro e desvio)','F;G','18;19','média'),(F,'Efluentes (ETEs)','H','20','média'),
     (R,'Eletricidade renovável x FV distribuída','E-M1','13','fraca'),(R,'Redução de consumo x iluminação LED','E-M3','14','fraca'),
     (R,'Resíduos sólidos','S-M1;S-M2','18;19','média'),(R,'Efluentes','S-M3','20','média'),
     (R,'Mudança modal (coletivo, trilhos e bicicleta)','M-M1','1;3;9;10;11;12','média'),(R,'Eletrificação do transporte público','M-M2','2;4;5','boa'),
     (S,'Iluminação pública LED','5.1','14','boa')]
pd.DataFrame(C, columns=['codigo_ibge','grupo','codigos_acao_plano','ids_medida_modelo','qualidade_correspondencia']).assign(
    status='provisório', fonte='julgamento do agente VALIDACAO (leitura dos nomes das ações); não elicitado com especialistas'
 ).to_csv(P/'correspondencia_medidas.csv', index=False, encoding='utf-8-sig')
print(len(d), 'linhas em controles.csv')
