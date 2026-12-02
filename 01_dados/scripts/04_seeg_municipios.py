"""SEEG 14.0 municípios -> seeg_municipios.csv (ano mais recente) e seeg_municipios_2020_2025.csv.
Unidade: tCO2e, GWP-AR5. Só linhas 'Emissão' (emissões brutas); remoções, NCI e bunkers ficam fora das colunas do contrato."""
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1]
d = pd.read_csv(R/'brutos/novos/seeg14_municipios_dados_2020_2025.csv.gz', dtype={'ID Território': str})
d.columns = ['tipo','setor','categoria','subcat','recorte','ativ','estado','municipio','id'] + list(d.columns[9:])
ANOS = [c for c in d.columns if c.isdigit()]
d['alocado'] = d.id.str.fullmatch(r'1\d{7}') & ~d.id.str.endswith('00000')
d['codigo_ibge'] = pd.to_numeric(d.id.str[1:].where(d.alocado), errors='coerce').astype('Int64')
E_ = d.tipo == 'Emissão'
GRUPOS = {
 'emis_energia': E_ & (d.setor == 'Energia'),                       # setor Energia do SEEG, INCLUI transportes
 'emis_transportes': E_ & (d.setor == 'Energia') & (d.categoria == 'Transportes'),
 'emis_residuos': E_ & (d.setor == 'Resíduos'),
 'emis_ippu': E_ & (d.setor == 'Processos Industriais'),
 'emis_agro': E_ & (d.setor == 'Agropecuária'),
 'emis_mut': E_ & (d.setor == 'Mudança de Uso da Terra e Floresta'),
 'emis_total': E_,
 # extras (fora do contrato)
 'emis_transp_passageiros': E_ & (d.categoria == 'Transportes') & (d.ativ == 'Transporte de passageiros'),
 'emis_transp_carga': E_ & (d.categoria == 'Transportes') & (d.ativ == 'Transporte de carga'),
 'emis_res_efluentes_domesticos': E_ & (d.categoria == 'Efluentes domésticos'),
 'emis_res_disposicao_final': E_ & (d.categoria == 'Disposição final'),
 'emis_energia_edificacoes': E_ & (d.setor == 'Energia') & (d.ativ == 'Edificações'),
 'remocoes_mut': (d.tipo == 'Remoção') & (d.setor == 'Mudança de Uso da Terra e Floresta'),
}
long = []
for g, m in GRUPOS.items():
    s = d[m & d.alocado].groupby('codigo_ibge')[ANOS].sum().stack().rename(g)
    long.append(s)
t = pd.concat(long, axis=1).fillna(0).reset_index().rename(columns={'level_1': 'ano'})
t['ano'] = t.ano.astype(int); t['codigo_ibge'] = t.codigo_ibge.astype(int)
t = t.sort_values(['codigo_ibge', 'ano'])
ult = max(t.ano)
t.to_csv(R/'processados/seeg_municipios_2020_2025.csv', index=False, encoding='utf-8-sig')
t[t.ano == ult].to_csv(R/'processados/seeg_municipios.csv', index=False, encoding='utf-8-sig')
# checagem: nacional (todas as linhas) x soma municipal (alocado) x não alocado
chk = []
for g, m in GRUPOS.items():
    for a in ('2024', '2025'):
        chk.append({'grupo': g, 'ano': int(a), 'nacional_t': d.loc[m, a].sum(), 'soma_municipios_t': d.loc[m & d.alocado, a].sum(), 'nao_alocado_t': d.loc[m & ~d.alocado, a].sum()})
chk = pd.DataFrame(chk); chk['pct_nao_alocado'] = (100*chk.nao_alocado_t/chk.nacional_t).round(1)
chk.to_csv(R/'processados/seeg_checagem_nacional.csv', index=False, encoding='utf-8-sig')
pd.set_option('display.width', 250); pd.set_option('display.float_format', '{:,.0f}'.format)
print(chk.to_string()); print('municípios:', t.codigo_ibge.nunique(), '| ano:', ult)
print(t[(t.codigo_ibge == 3304557)].T)
na = d[E_ & ~d.alocado].groupby(['setor', 'categoria'])['2025'].sum()/1e6
pd.set_option('display.float_format', '{:,.2f}'.format); print(na[na > 0.5])
