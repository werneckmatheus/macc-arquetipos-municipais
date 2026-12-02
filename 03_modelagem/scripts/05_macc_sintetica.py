"""Etapa 3 (protótipo) - MACC sintética para todos os municípios, com a mesma lógica da calculadora em Excel."""
from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from openpyxl import load_workbook
R = Path(__file__).resolve().parents[2]; S = R/'03_modelagem/saidas'; F = R/'03_modelagem/figuras'
wb = load_workbook(R/'06_ferramenta/Modelo_MACC_sintetica_preliminar.xlsx')
lib = pd.DataFrame([[c.value for c in r] for r in wb['Biblioteca'].iter_rows(min_row=2, max_row=23, max_col=8)],
                   columns=['id','medida','setor','indicador','ref_rio','pot_rio','mac_rio','competencia'])
lib['ref_rio'] = pd.to_numeric(lib.ref_rio, errors='coerce')   # valor fixo quando a referência do projeto difere do indicador do Censo
ele = pd.DataFrame([[c.value for c in r] for r in wb['Elegibilidade'].iter_rows(min_row=2, max_row=23, max_col=9)],
                   columns=['id','medida','A1','A2','A3','A4','A5','A6','A7']).set_index('id')
m = pd.read_csv(S/'arquetipos_municipios_preliminar.csv')[['codigo_ibge','nome','uf','arquetipo','nome_arquetipo']]
b = pd.read_csv(R/'01_dados/processados/base_municipal_preliminar.csv')
b['pop_total']=b.populacao; b['pop_urbana']=b.populacao*b.pct_pop_urbana/100
b['pop_sem_esgoto']=b.populacao*(1-b.pct_esgoto_rede/100); b['pop_com_coleta']=b.populacao*b.pct_lixo_coletado/100
m = m.merge(b[['codigo_ibge','pop_total','pop_urbana','pop_sem_esgoto','pop_com_coleta','area_km2']], on='codigo_ibge')
rio = m[m.codigo_ibge==3304557].iloc[0]
rows=[]
for _,x in m.iterrows():
    for _,l in lib.iterrows():
        el = ele.loc[l.id, x.arquetipo]
        if l.indicador=='pendente': pot=np.nan
        elif el=='N': pot=0.0
        else: pot = x[l.indicador]/(l.ref_rio if pd.notna(l.ref_rio) else rio[l.indicador])*l.pot_rio
        rows.append((x.codigo_ibge,x.nome,x.uf,x.arquetipo,l.id,l.medida,l.setor,el,pot,l.mac_rio,l.competencia))
r = pd.DataFrame(rows, columns=['codigo_ibge','nome','uf','arquetipo','id_medida','medida','setor','elegibilidade','potencial_tco2e_ano','mac_r_tco2e','competencia'])
r['custo_anual_r'] = r.potencial_tco2e_ano*r.mac_r_tco2e
r.to_csv(S/'macc_sintetica_municipios_preliminar.csv', index=False, encoding='utf-8-sig')
tot = r.groupby(['codigo_ibge','nome','uf','arquetipo']).agg(potencial=('potencial_tco2e_ano','sum'), custo=('custo_anual_r','sum')).reset_index()
tot = tot.merge(m[['codigo_ibge','pop_total']], on='codigo_ibge'); tot['mac_medio']=tot.custo/tot.potencial; tot['t_por_mil_hab']=tot.potencial/tot.pop_total*1000
mun_share = r[r.competencia.str.startswith('Municipal')].groupby('codigo_ibge').potencial_tco2e_ano.sum()/r.groupby('codigo_ibge').potencial_tco2e_ano.sum()
tot['pct_competencia_municipal']=tot.codigo_ibge.map(mun_share)
arq = tot.groupby('arquetipo').agg(municipios=('codigo_ibge','size'), potencial_total_t=('potencial','sum'), custo_total=('custo','sum'),
        mediana_t_por_mil_hab=('t_por_mil_hab','median'), mediana_pct_comp_municipal=('pct_competencia_municipal','median')).reset_index()
arq['mac_medio_ponderado']=arq.custo_total/arq.potencial_total_t
print(arq.round(3).to_string())
# checagem de cima para baixo: soma nacional x emissões setoriais do SEEG 13 (ano 2024)
SEEG = {'Universalização do esgotamento sanitário':('Efluentes líquidos domésticos',25.2), 'Tratamento de resíduos com recuperação energética (Lixo Zero UTM + WTE)':('Disposição final de resíduos sólidos',63.1)}
chk = pd.DataFrame([dict(medida=k, potencial_nacional_Mt=r[r.medida==k].potencial_tco2e_ano.sum()/1e6, subsetor_SEEG=v[0], emissoes_SEEG_2024_Mt=v[1]) for k,v in SEEG.items()])
chk['potencial_sobre_emissoes'] = chk.potencial_nacional_Mt/chk.emissoes_SEEG_2024_Mt
chk['situacao'] = np.where(chk.potencial_sobre_emissoes>1,'INCONSISTENTE: potencial maior que as emissões','plausível (abaixo das emissões do subsetor)')
chk.to_csv(S/'checagem_top_down_SEEG.csv', index=False, encoding='utf-8-sig'); print(chk.round(2).to_string())
print('TOTAL NACIONAL (Mt/ano):', round(r.potencial_tco2e_ano.sum()/1e6,2), '| por setor:', (r.groupby('setor').potencial_tco2e_ano.sum()/1e6).round(2).to_dict())
tot.to_csv(S/'macc_sintetica_totais_por_municipio.csv', index=False, encoding='utf-8-sig'); arq.to_csv(S/'macc_sintetica_resumo_por_arquetipo.csv', index=False, encoding='utf-8-sig')
# figura: curvas sintéticas de exemplo
nm=pd.read_csv(S/'arquetipos_municipios_preliminar.csv').set_index('nome')
EX=[int(nm.loc[n,'codigo_ibge']) if not isinstance(nm.loc[n,'codigo_ibge'],pd.Series) else int(nm.loc[n].query(f"uf=='{u}'").codigo_ibge.iloc[0]) for n,u in [('Rio de Janeiro','RJ'),('Nova Serrana','MG'),('Uruguaiana','RS'),('Sorriso','MT'),('Altamira','PA'),('Breves','PA')]]
cor={'Transportes':'#2E86C1','Energia estacionária':'#E67E22','Resíduos':'#8E44AD','Saneamento':'#16A085','Saneamento e habitação':'#C0392B','Soluções baseadas na natureza':'#27AE60'}
fig, axs = plt.subplots(3,2, figsize=(12,11))
for ax,c in zip(axs.flat,EX):
    d = r[(r.codigo_ibge==c)&(r.potencial_tco2e_ano>0)].sort_values('mac_r_tco2e')
    x0=0
    for _,q in d.iterrows():
        h=np.clip(q.mac_r_tco2e,-4000,4000); ax.bar(x0,h,width=q.potencial_tco2e_ano,align='edge',color=cor[q.setor],edgecolor='white',lw=.4)
        x0+=q.potencial_tco2e_ano
    t=tot[tot.codigo_ibge==c].iloc[0]
    ax.set_title(f"{t.nome} ({t.uf}) · {t.arquetipo} — {t.potencial:,.0f} tCO₂e/ano".replace(',','.'), fontsize=10)
    ax.axhline(0,color='black',lw=.6); ax.set_ylim(-4300,4300); ax.grid(axis='y',alpha=.3); ax.set_ylabel('R$/tCO₂e',fontsize=8); ax.set_xlabel('abatimento acumulado (tCO₂e/ano)',fontsize=8); ax.tick_params(labelsize=8)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p: f'{v:,.0f}'.replace(',','.')))
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=v,label=k) for k,v in cor.items() if k in set(r[r.potencial_tco2e_ano>0].setor)], loc='lower center', ncol=3, fontsize=9, frameon=False)
fig.suptitle('MACC sintéticas preliminares (escala linear a partir da escala base do Rio; MAC limitado visualmente a ±R$ 4.000/tCO₂e)', fontsize=11)
fig.tight_layout(rect=(0,0.05,1,0.97)); fig.savefig(F/'04_macc_sinteticas_exemplos.png', dpi=150); plt.close()
print(tot[tot.codigo_ibge.isin(EX)].round(2).to_string())
