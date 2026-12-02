"""Validação externa (H2): compara a MACC sintética com inventários e planos climáticos dos municípios de controle.

Uso:
    python validacao.py                      # modelo v1 -> saidas/comparacao_v1.csv
    python validacao.py --modelo CAMINHO.csv --rotulo v2

Entradas
    controles.csv                 inventários (tipo_linha = inventario) e potenciais dos planos (tipo_linha = potencial)
    correspondencia_medidas.csv   pares ação do plano x medidas do modelo (status provisório)
    saída do modelo               colunas codigo_ibge, setor, potencial_tco2e_ano, mac_r_tco2e, medida (id_medida, se houver)

Saídas (em saidas/)
    comparacao_<rotulo>.csv        por município, setor e ano de inventário: razão potencial/emissões, erro relativo, tau
    comparacao_<rotulo>_pares.csv  por par ação do plano x medidas do modelo

Funções principais: erro_relativo, tau_kendall, razao_potencial_emissoes, comparar.
"""
from pathlib import Path
import argparse
import math
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
MODELO_V1 = RAIZ / '03_modelagem/saidas/macc_sintetica_municipios_preliminar.csv'

# setor do modelo -> setor dos inventários (GPC)
MAPA_SETOR = {'Transportes': 'Transportes', 'Energia estacionária': 'Energia estacionária',
              'Resíduos': 'Resíduos sólidos', 'Saneamento': 'Efluentes'}
AGREGADOS = {'Resíduos (total)': ['Resíduos sólidos', 'Efluentes'],
             'Total': None}  # None = todos os setores do modelo com potencial calculado
MIN_SETORES_PLANO = 3     # nº mínimo de setores com potencial no plano para calcular o erro relativo por setor
ANO_ALVO_PADRAO = 2030   # horizonte da MACC do Rio; se o plano não tiver 2030, usa o ano-alvo disponível


def erro_relativo(sintetico, referencia):
    """(sintético - referência) / referência. Devolve NaN se a referência faltar ou for zero."""
    if referencia is None or pd.isna(referencia) or referencia == 0 or pd.isna(sintetico):
        return float('nan')
    return (sintetico - referencia) / referencia


def tau_kendall(x, y):
    """Tau-b de Kendall entre duas listas pareadas (trata empates). Devolve (tau, n). NaN se n < 3 ou sem variação."""
    pares = [(a, b) for a, b in zip(x, y) if not (pd.isna(a) or pd.isna(b))]
    n = len(pares)
    if n < 3:
        return float('nan'), n
    conc = disc = emp_x = emp_y = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = pares[i][0] - pares[j][0]
            dy = pares[i][1] - pares[j][1]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                emp_x += 1
            elif dy == 0:
                emp_y += 1
            elif dx * dy > 0:
                conc += 1
            else:
                disc += 1
    den = math.sqrt((conc + disc + emp_x) * (conc + disc + emp_y))
    return ((conc - disc) / den if den else float('nan')), n


def razao_potencial_emissoes(potencial, emissoes):
    """Potencial sintético / emissões do inventário. Tem de ficar abaixo de 1."""
    if emissoes is None or pd.isna(emissoes) or emissoes == 0 or pd.isna(potencial):
        return float('nan')
    return potencial / emissoes


def _ler(caminho):
    return pd.read_csv(caminho, encoding='utf-8-sig')


def potencial_sintetico_por_setor(modelo, codigo):
    """Soma o potencial do modelo por setor de inventário, mais os agregados. Medidas sem potencial (NaN) ficam de fora."""
    m = modelo[(modelo.codigo_ibge == codigo) & modelo.potencial_tco2e_ano.notna()].copy()
    m['setor_inv'] = m.setor.map(MAPA_SETOR)
    s = m.dropna(subset=['setor_inv']).groupby('setor_inv').potencial_tco2e_ano.sum().to_dict()
    for nome, partes in AGREGADOS.items():
        s[nome] = m.potencial_tco2e_ano.sum() if partes is None else sum(s.get(p, 0.0) for p in partes)
    n_sem = int(modelo[(modelo.codigo_ibge == codigo)].potencial_tco2e_ano.isna().sum())
    return s, n_sem


def _ano_alvo(pot_mun):
    anos = sorted(a for a in pot_mun.ano_alvo.dropna().unique())
    if not anos:
        return None
    return ANO_ALVO_PADRAO if ANO_ALVO_PADRAO in anos else anos[0]


def comparar_pares(modelo, controles, corresp):
    """Uma linha por par (ação/meta do plano x medidas do modelo), com erro relativo; e o tau por município."""
    pot = controles[(controles.tipo_linha == 'potencial') & controles.potencial_plano_t.notna()]
    linhas = []
    for cod, grupo in corresp.groupby('codigo_ibge'):
        p = pot[pot.codigo_ibge == cod]
        alvo = _ano_alvo(p)
        p = p if alvo is None else p[p.ano_alvo == alvo]
        mm = modelo[modelo.codigo_ibge == cod]
        for _, c in grupo.iterrows():
            acoes = [a.strip() for a in str(c.codigos_acao_plano).split(';')]
            ids = [int(i) for i in str(c.ids_medida_modelo).split(';')]
            pl = p[p.codigo_acao.astype(str).isin(acoes)]
            if len(pl) < len(acoes):
                continue  # falta valor no plano para alguma ação do par
            sint = mm[mm.id_medida.isin(ids)].potencial_tco2e_ano.sum(min_count=1)
            plano = pl.potencial_plano_t.sum()
            linhas.append(dict(codigo_ibge=cod, municipio=pl.municipio.iloc[0], grupo=c.grupo, codigos_acao_plano=c.codigos_acao_plano,
                               ids_medida_modelo=c.ids_medida_modelo, qualidade_correspondencia=c.qualidade_correspondencia,
                               ano_alvo_plano=alvo, potencial_plano_t=plano, potencial_sintetico_t=sint,
                               erro_relativo=erro_relativo(sint, plano), razao_sintetico_plano=razao_potencial_emissoes(sint, plano)))
    pares = pd.DataFrame(linhas)
    taus = {}
    if len(pares):
        pares['posto_plano'] = pares.groupby('codigo_ibge').potencial_plano_t.rank(ascending=False)
        pares['posto_sintetico'] = pares.groupby('codigo_ibge').potencial_sintetico_t.rank(ascending=False)
        for cod, g in pares.groupby('codigo_ibge'):
            taus[cod] = tau_kendall(g.potencial_plano_t.tolist(), g.potencial_sintetico_t.tolist())
    return pares, taus


def comparar(modelo, controles, corresp):
    """Tabela principal: município x setor x ano de inventário."""
    inv = controles[controles.tipo_linha == 'inventario']
    pot = controles[(controles.tipo_linha == 'potencial') & controles.potencial_plano_t.notna()]
    pares, taus = comparar_pares(modelo, controles, corresp)
    linhas = []
    for cod, gi in inv.groupby('codigo_ibge'):
        sint, n_sem = potencial_sintetico_por_setor(modelo, cod)
        p = pot[pot.codigo_ibge == cod]
        alvo = _ano_alvo(p)
        p = p if alvo is None else p[p.ano_alvo == alvo]
        red = p[p.tipo_potencial == 'redução'].groupby('setor').potencial_plano_t.sum().to_dict()
        comp = p[p.tipo_potencial == 'compensação'].groupby('setor').potencial_plano_t.sum().to_dict()
        n_acoes = p[p.tipo_potencial == 'redução'].groupby('setor').size().to_dict()
        # erro por setor só faz sentido se o plano quantifica o setor inteiro; com uma ação isolada, a comparação fica só nos pares
        if len([k for k in MAPA_SETOR.values() if k in red]) < MIN_SETORES_PLANO:
            red, comp, n_acoes = {}, {}, {}
        for nome, partes in AGREGADOS.items():
            chaves = list(red) if partes is None else [k for k in partes if k in red]
            if chaves:
                red[nome] = sum(red[k] for k in chaves); n_acoes[nome] = sum(n_acoes[k] for k in chaves)
            chaves = list(comp) if partes is None else [k for k in partes if k in comp]
            if chaves:
                comp[nome] = sum(comp[k] for k in chaves)
        # ordenação por setor (só os 4 setores de base)
        base = [s for s in MAPA_SETOR.values() if s in red and s in sint]
        tau_set, n_set = tau_kendall([red[s] for s in base], [sint[s] for s in base])
        tau_med, n_med = taus.get(cod, (float('nan'), 0))
        e = gi.groupby(['setor', 'ano'], as_index=False).agg(
            emissoes_inventario_t=('emissoes_inventario_t', 'sum'), referencia=('referencia', 'max'),
            gwp=('gwp', 'first'), status_inventario=('status', lambda s: 'provisório' if (s == 'provisório').any() else 'transcrito'))
        for _, r in e.iterrows():
            ps = sint.get(r.setor, float('nan'))
            razao = razao_potencial_emissoes(ps, r.emissoes_inventario_t)
            # ações do plano com par no modelo, por setor (erro "comparável")
            linhas.append(dict(
                codigo_ibge=cod, municipio=gi.municipio.iloc[0], uf=gi.uf.iloc[0], arquetipo=gi.arquetipo.iloc[0], papel=gi.papel.iloc[0],
                setor=r.setor, ano_inventario=r.ano, inventario_de_referencia=r.referencia, gwp_inventario=r.gwp,
                status_inventario=r.status_inventario, emissoes_inventario_t=r.emissoes_inventario_t,
                potencial_sintetico_t=ps, razao_sintetico_emissoes=razao,
                checagem_razao=('sem dado' if pd.isna(razao) else 'ok (< 1)' if razao < 1 else 'INCONSISTENTE (>= 1)'),
                ano_alvo_plano=alvo if r.setor in red else pd.NA,
                potencial_plano_reducao_t=red.get(r.setor, float('nan')), n_acoes_plano=n_acoes.get(r.setor, pd.NA),
                potencial_plano_compensacao_t=comp.get(r.setor, float('nan')),
                razao_plano_emissoes=razao_potencial_emissoes(red.get(r.setor, float('nan')), r.emissoes_inventario_t),
                erro_relativo_vs_plano=erro_relativo(ps, red.get(r.setor)),
                tau_kendall_setores=tau_set, n_setores_tau=n_set, tau_kendall_medidas=tau_med, n_pares_tau=n_med,
                medidas_modelo_sem_potencial=n_sem))
    ordem = {s: i for i, s in enumerate(['Transportes', 'Energia estacionária', 'Resíduos sólidos', 'Efluentes', 'Resíduos (total)', 'Total'])}
    out = pd.DataFrame(linhas)
    out['_o'] = out.setor.map(ordem)
    out = out.sort_values(['papel', 'codigo_ibge', 'ano_inventario', '_o']).drop(columns='_o')
    return out, pares


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--modelo', default=str(MODELO_V1))
    ap.add_argument('--rotulo', default='v1')
    a = ap.parse_args()
    modelo = _ler(a.modelo)
    if 'id_medida' not in modelo.columns and 'id' in modelo.columns:
        modelo = modelo.rename(columns={'id': 'id_medida'})
    controles = _ler(AQUI / 'controles.csv')
    corresp = _ler(AQUI / 'correspondencia_medidas.csv')
    faltam = set(controles.codigo_ibge) - set(modelo.codigo_ibge)
    if faltam:
        print('AVISO: municípios de controle ausentes do modelo:', sorted(faltam))
    out, pares = comparar(modelo, controles, corresp)
    saidas = AQUI / 'saidas'; saidas.mkdir(exist_ok=True)
    out.to_csv(saidas / f'comparacao_{a.rotulo}.csv', index=False, encoding='utf-8-sig')
    pares.to_csv(saidas / f'comparacao_{a.rotulo}_pares.csv', index=False, encoding='utf-8-sig')
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
    ref = out[out.inventario_de_referencia == 1]
    print(ref[['municipio', 'setor', 'ano_inventario', 'emissoes_inventario_t', 'potencial_sintetico_t', 'razao_sintetico_emissoes',
               'potencial_plano_reducao_t', 'erro_relativo_vs_plano']].round(3).to_string(index=False))
    print(out.groupby('municipio')[['tau_kendall_setores', 'n_setores_tau', 'tau_kendall_medidas', 'n_pares_tau']].first().round(3))
    print(pares.round(3).to_string(index=False))
    inc = out[out.checagem_razao.str.startswith('INCONS')]
    print('Linhas com potencial >= emissões:', len(inc))


if __name__ == '__main__':
    main()
