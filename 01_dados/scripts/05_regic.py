"""REGIC 2018 -> regic_municipios.csv. A unidade do REGIC é a Cidade (município isolado ou Arranjo Populacional);
cada município integrante de um arranjo recebe a hierarquia do arranjo."""
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1]
c = pd.read_excel(R/'brutos/novos/REGIC2018_Cidades_v2.xlsx', sheet_name=0, engine='calamine')[['COD_CIDADE', 'NOME_CIDADE', 'VAR09', 'VAR10']]
a = pd.read_excel(R/'brutos/novos/REGIC2018_Arranjos_Populacionais_v2.xlsx', sheet_name=0, engine='calamine')
a.columns = ['codigo_ibge', 'nome_mun', 'cod_ap', 'nome_ap', 'tipo_ap']
c['VAR09'] = c.VAR09.astype(str).str.strip()
ORD = {k: i+1 for i, k in enumerate(['1A', '1B', '1C', '2A', '2B', '2C', '3A', '3B', '4A', '4B', '5'])}
mun = pd.read_csv(R/'processados/censo_pib_oficial.csv')[['codigo_ibge']]
mun = pd.concat([mun, pd.DataFrame({'codigo_ibge': [5101837]})], ignore_index=True)
m = mun.merge(a[['codigo_ibge', 'cod_ap']], on='codigo_ibge', how='left')
m['cod_cidade'] = m.cod_ap.fillna(m.codigo_ibge).astype(int)
m = m.merge(c, left_on='cod_cidade', right_on='COD_CIDADE', how='left')
m['em_arranjo'] = m.cod_ap.notna().astype(int)
out = pd.DataFrame({'codigo_ibge': m.codigo_ibge, 'nivel_hierarquia': m.VAR10.str.strip(), 'nivel_ordem': m.VAR09.map(ORD).astype('Int64'),
                    'nivel_codigo': m.VAR09, 'cod_cidade_regic': m.cod_cidade, 'nome_cidade_regic': m.NOME_CIDADE, 'em_arranjo_populacional': m.em_arranjo})
out['status'] = out.nivel_ordem.notna().map({True: 'ok', False: 'sem classificação no REGIC 2018'})
out.sort_values('codigo_ibge').to_csv(R/'processados/regic_municipios.csv', index=False, encoding='utf-8-sig')
print(len(out), out.codigo_ibge.duplicated().sum(), out.status.value_counts().to_dict())
print(out[out.status != 'ok'])
print('arranjos: municípios', len(a), 'dup', a.codigo_ibge.duplicated().sum(), '| fora da lista IBGE', (~a.codigo_ibge.isin(mun.codigo_ibge)).sum(), '| APs', a.cod_ap.nunique(), '| APs sem cidade', (~a.cod_ap.isin(c.COD_CIDADE)).sum())
print('cidades REGIC não usadas:', (~c.COD_CIDADE.isin(out.cod_cidade_regic)).sum(), '| cidades isoladas que são membro não-núcleo de AP:', c.COD_CIDADE.isin(a[a.codigo_ibge != a.cod_ap].codigo_ibge).sum())
print(out.groupby(['nivel_ordem', 'nivel_codigo', 'nivel_hierarquia']).agg(municipios=('codigo_ibge', 'size'), cidades=('cod_cidade_regic', 'nunique')))
print(out[out.codigo_ibge.isin([1500602, 3304557, 5107925, 3145208, 4322400, 3303302])].to_string())
