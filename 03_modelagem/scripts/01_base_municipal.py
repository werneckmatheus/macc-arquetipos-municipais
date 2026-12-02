"""Etapa 2 - monta a base municipal integrada para os arquétipos (versão preliminar)."""
from pathlib import Path
import pandas as pd, pyreadr, numpy as np
R = Path(__file__).resolve().parents[2]; B = R/'01_dados/brutos'; P = R/'01_dados/processados'
c22 = pd.read_csv(B/'base_saneamento_2022.csv')
mun = pd.read_csv(B/'municipios_kelvins.csv')[['codigo_ibge','nome','latitude','longitude','capital']]
at = list(pyreadr.read_r(str(B/'pnud_muni.rda')).values())[0]
at = at[at.ano==2010].copy()
at['codigo_ibge'] = at.codmun7.astype(int)
at['pct_emp_industria_2010'] = at.p_transf + at.p_extr          # % ocupados na indústria de transformação + extrativa
at['pct_emp_servicos_2010'] = at.p_serv + at.p_com
at = at[['codigo_ibge','pct_emp_industria_2010','pct_emp_servicos_2010','idhm','rdpc']].rename(columns={'idhm':'idhm_2010','rdpc':'renda_pc_2010'})
base = mun.merge(c22.drop(columns=['municipio']), on='codigo_ibge', how='left').merge(at, on='codigo_ibge', how='left')
base['capital'] = base.capital.astype(int)
base['log_populacao'] = np.log10(base.populacao)
base['status_dados'] = np.where(base.populacao.isna(),'sem dados Censo 2022 na base usada', np.where(base.pct_emp_industria_2010.isna(),'sem Atlas 2010 (município criado após 2010)','completo'))
base.to_csv(P/'base_municipal_preliminar.csv', index=False, encoding='utf-8-sig')
print(base.shape); print(base.status_dados.value_counts())
