"""Monta matriz_desempenho.csv e perfis_pesos.csv (insumos do MCDA).

C1 (MAC) e C2 (abatimento) vêm do modelo v1: dict T2 e lista MED de
03_modelagem/scripts/04_planilhas_metodos_e_modelo.py (lidos por análise sintática,
sem executar o script, que regrava planilhas de outro agente).
C3-C6: escala ordinal 1-5 PROVISÓRIA, atribuída pelo agente MCDA pela lógica da medida
e por literatura geral. NÃO é julgamento de especialistas; será substituída por indicadores e pelo painel.
"""
import ast
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
SCRIPT = RAIZ / "03_modelagem/scripts/04_planilhas_metodos_e_modelo.py"


def ler_t2_med():
    """Extrai T2 e MED do script de modelagem sem executá-lo."""
    arvore = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    achados = {}
    for no in arvore.body:
        if isinstance(no, ast.Assign) and len(no.targets) == 1 and getattr(no.targets[0], "id", None) in ("T2", "MED"):
            achados[no.targets[0].id] = ast.literal_eval(no.value)
    return achados["T2"], achados["MED"]


F_LOG = "lógica da medida (atribuição do agente MCDA)"
F_AR = "lógica da medida; literatura geral sobre poluição do ar urbana (OMS; IEMA)"
F_EQ = "lógica da medida; literatura geral sobre cobenefícios sociais da mitigação urbana"
F_AD = "lógica da medida; literatura geral sobre adaptação urbana (IPCC AR6 WGII, cap. 6)"
F_C6 = "coluna competência de MED; ordem de grandeza do investimento pela escala da Tabela 2"

# id: (C3, justificativa C3, C4, justificativa C4, C5, justificativa C5, C6, justificativa C6)
ORDINAIS = {
1: (4, "Ônibus Euro VI substituem diesel mais antigo em corredores densos; corta MP e NOx, mas segue a diesel",
    4, "Amplia a oferta de BRT em áreas periféricas dependentes de transporte coletivo",
    1, "Sem contribuição direta para adaptação",
    4, "Concessão municipal; frota convencional; MAC negativo"),
2: (5, "Elimina emissões de escapamento em corredores de alta exposição",
    3, "Mesmo público do BRT, sem ganho adicional de acesso; emprego modesto",
    1, "Sem contribuição direta para adaptação",
    3, "Concessão municipal; CAPEX alto de ônibus articulados elétricos e recarga"),
3: (3, "Mais fluidez e migração modal reduzem emissões de forma moderada",
    4, "Ganho de tempo para usuários de ônibus, em maioria de menor renda",
    1, "Sem contribuição direta para adaptação",
    5, "Competência municipal plena; baixo CAPEX (sinalização e fiscalização)"),
4: (5, "Substitui 1.000 ônibus diesel em toda a malha; maior corte de MP e NOx da carteira",
    3, "Beneficia usuários de ônibus; pouco emprego local adicional",
    1, "Sem contribuição direta para adaptação",
    2, "Concessão municipal; CAPEX muito alto e dependência de reequilíbrio contratual"),
5: (4, "Reduz a exposição de crianças ao diesel; frota pequena",
    4, "Atende alunos da rede pública",
    1, "Sem contribuição direta para adaptação",
    4, "Competência municipal; frota pequena"),
6: (3, "Frota leve de alta quilometragem; ganho moderado em NOx (táxis flex/GNV, não diesel)",
    2, "Reduz o custo operacional dos taxistas; alcance social limitado",
    1, "Sem contribuição direta para adaptação",
    2, "Depende de adesão privada; município só regula e induz"),
7: (2, "Efeito indireto, via adoção de veículos elétricos",
    1, "Beneficia sobretudo proprietários de veículos elétricos, de renda mais alta",
    1, "Sem contribuição direta para adaptação",
    3, "Compartilhada com agentes privados; CAPEX baixo"),
8: (4, "Substitui caminhões diesel de carga urbana, fonte relevante de MP e NOx",
    2, "Benefício concentrado em operadores logísticos",
    1, "Sem contribuição direta para adaptação",
    2, "Investimento e operação privados; município articula"),
9: (3, "Migração modal para trilho elétrico; efeito moderado e localizado",
    3, "Obra gera emprego; atende sobretudo a área central",
    1, "Sem contribuição direta para adaptação",
    2, "Concessão municipal; CAPEX muito alto por km"),
10: (3, "Migração modal para sistema elétrico; efeito moderado e localizado",
     3, "Obra gera emprego; alcance depende do traçado",
     1, "Sem contribuição direta para adaptação",
     2, "Concessão municipal; CAPEX muito alto; tecnologia nova no país"),
11: (3, "Migração modal de curta distância; efeito moderado em MP e NOx",
     4, "Modo de baixo custo para o usuário; obras intensivas em mão de obra",
     1, "Contribuição direta pequena para adaptação",
     5, "Competência municipal plena; CAPEX baixo por km"),
12: (2, "Escala pequena; substitui poucas viagens motorizadas",
     2, "Estações tendem a se concentrar em áreas de maior renda",
     1, "Sem contribuição direta para adaptação",
     4, "Municipal; modelo de concessão com patrocínio já em operação"),
13: (1, "Desloca geração da rede; sem efeito sobre poluentes locais",
     3, "Instalação gera emprego local; reduz a conta de prédios públicos",
     2, "Alguma resiliência energética se associada a armazenamento",
     4, "Municipal (prédios próprios); MAC negativo; financiamento disponível"),
14: (1, "Reduz consumo de eletricidade; sem efeito sobre poluentes locais",
     3, "Melhora a iluminação e a segurança em bairros periféricos; pouco emprego",
     1, "Sem contribuição direta para adaptação",
     5, "Municipal; modelo de PPP com a contribuição de iluminação pública consolidado"),
15: (2, "Substitui geradores diesel, mas em poucas horas por ano",
     1, "Sem benefício social direto",
     2, "Aumenta a confiabilidade de serviço crítico",
     1, "Decisão privada; fora da competência municipal"),
16: (4, "Desliga motores auxiliares de navios atracados junto à área urbana (MP, NOx, SOx)",
     1, "Sem benefício social direto além da qualidade do ar no entorno",
     1, "Sem contribuição direta para adaptação",
     1, "Autoridade portuária federal/estadual e terminais privados"),
17: (1, "Evita emissão de metano; sem efeito sobre MP2,5 e NOx",
     1, "Sem benefício social direto",
     1, "Sem contribuição direta para adaptação",
     1, "Concessão estadual de gás canalizado; fora da competência municipal"),
18: (2, "Reduz disposição em aterro; a recuperação energética traz emissões atmosféricas controladas",
     3, "Empregos em triagem e operação; exige integração dos catadores",
     2, "Menos resíduo disposto reduz pressão sobre aterros e drenagem",
     2, "Municipal, mas CAPEX muito alto e licenciamento complexo"),
19: (2, "Efeito pequeno sobre poluentes locais",
     2, "Emprego modesto; benefício concentrado em grandes geradores",
     1, "Sem contribuição direta para adaptação",
     3, "Compartilhada com grandes geradores; escala e CAPEX moderados"),
20: (2, "Grande ganho de saúde pela via hídrica, mas pequeno em MP2,5 e NOx, que definem o critério",
     5, "Atende população sem saneamento; obras intensivas em mão de obra",
     4, "Melhora a segurança hídrica e reduz risco sanitário em inundações",
     3, "Titularidade municipal com concessão; CAPEX muito alto, com financiamento setorial"),
21: (2, "Efeito indireto e pequeno sobre poluentes atmosféricos",
     5, "Dirigida a moradores de assentamentos precários",
     5, "Drenagem, contenção de encostas e moradia segura",
     3, "Competência municipal; CAPEX muito alto por domicílio"),
22: (2, "Vegetação retém parte do particulado; efeito marginal",
     4, "Emprega mão de obra local em comunidades de encosta",
     5, "Estabiliza encostas, reduz ilhas de calor e protege mananciais",
     4, "Municipal; baixo CAPEX por hectare; programa já existente"),
}

FONTES = {"C3": F_AR, "C4": F_EQ, "C5": F_AD, "C6": F_C6}


def montar_matriz() -> pd.DataFrame:
    T2, MED = ler_t2_med()
    linhas = []
    for (i, medida, setor, _ind, _eleg, comp) in MED:
        abat, mac, escala = T2[i]
        c3, j3, c4, j4, c5, j5, c6, j6 = ORDINAIS[i]
        linhas.append({
            "id": i, "medida": medida, "setor": setor, "competencia": comp, "escala_base_rio": escala,
            "C1": mac, "C2": abat, "C3": c3, "C4": c4, "C5": c5, "C6": c6,
            "fonte_C1": "Tabela 2 do Relatório Final MACC Rio 2030, escala base (dict T2 do modelo v1); MAC em R$/tCO2e",
            "fonte_C2": "Tabela 2 do Relatório Final MACC Rio 2030, escala base (dict T2 do modelo v1); tCO2e/ano",
            "justificativa_C3": j3, "fonte_C3": FONTES["C3"],
            "justificativa_C4": j4, "fonte_C4": FONTES["C4"],
            "justificativa_C5": j5, "fonte_C5": FONTES["C5"],
            "justificativa_C6": j6, "fonte_C6": FONTES["C6"],
            "status": "provisório",
            "observacao_status": "C3-C6: notas ordinais atribuídas pelo agente MCDA, sem painel; C1-C2: modelo v1 (escala base do Rio)",
        })
    return pd.DataFrame(linhas)


def montar_perfis() -> pd.DataFrame:
    rot = "ilustrativo — não elicitado"
    perfis = [
        ("Pesos iguais", [1 / 6] * 6, "Referência neutra"),
        ("Restrição orçamentária", [0.35, 0.15, 0.10, 0.10, 0.05, 0.25], "Ênfase em custo-efetividade e viabilidade"),
        ("Saúde e equidade", [0.10, 0.10, 0.30, 0.30, 0.10, 0.10], "Ênfase em saúde pública e justiça climática"),
        ("Descarbonização máxima", [0.15, 0.45, 0.10, 0.10, 0.10, 0.10], "Ênfase na escala do abatimento"),
    ]
    linhas = []
    for nome, w, desc in perfis:
        assert abs(sum(w) - 1) < 1e-9
        linhas.append({"perfil": nome, **{f"C{j+1}": w[j] for j in range(6)}, "descricao": desc, "status": rot})
    return pd.DataFrame(linhas)


if __name__ == "__main__":
    md = montar_matriz()
    md.to_csv(AQUI / "matriz_desempenho.csv", index=False, encoding="utf-8-sig")
    pf = montar_perfis()
    pf.to_csv(AQUI / "perfis_pesos.csv", index=False, encoding="utf-8-sig")
    print(md[["id", "medida", "C1", "C2", "C3", "C4", "C5", "C6"]].to_string(index=False))
    print(pf.to_string(index=False))
