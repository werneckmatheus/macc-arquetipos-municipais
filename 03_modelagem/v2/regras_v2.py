"""Regras compartilhadas do modelo v2 (usadas por macc_sintetica_v2.py e por 06_ferramenta/gerar_ferramenta_v2.py).

1) Teto substituto: onde o SEEG municipal não dá emissão positiva do subsetor (sedes de aterro com crédito de metano,
   municípios com transporte zerado), o teto passa a ser a mediana per capita do arquétipo × população. PROVISÓRIO.
2) Porte mínimo: medidas de alta escala mínima só são elegíveis acima de um limiar de população, qualquer que seja o
   arquétipo. Limiares PROVISÓRIOS, definidos para o protótipo (a calibrar com as fichas e a literatura).
"""
import pandas as pd

TETOS = ['teto_seeg_transp_passageiros', 'teto_seeg_transp_carga', 'teto_seeg_disposicao_final', 'teto_seeg_efluentes_domesticos']
# população mínima por medida (habitantes)
POP_MIN = {1: 500_000, 2: 500_000, 9: 500_000, 10: 500_000,      # BRT Euro VI, e-BRT, VLT, VLP
           3: 100_000, 8: 100_000, 12: 100_000}                   # BRS, hubs de caminhões elétricos, bicicletas compartilhadas
POP_MIN_FONTE = 'limiar provisório do protótipo (escala mínima de sistemas de média e alta capacidade); a calibrar'

def preencher_tetos(base: pd.DataFrame) -> pd.DataFrame:
    """Devolve a base com os tetos sempre preenchidos e uma coluna <teto>_origem ('SEEG' ou 'estimado')."""
    b = base.copy()
    for c in TETOS:
        pc = (b[c] / b.populacao)
        med = pc.groupby(b.arquetipo).transform('median')          # mediana ignora os vazios
        falta = b[c].isna()
        b[c + '_origem'] = falta.map({False: 'SEEG 14 (2025)', True: 'estimado: mediana per capita do arquétipo × população (provisório)'})
        b.loc[falta, c] = (med * b.populacao)[falta]
    return b
