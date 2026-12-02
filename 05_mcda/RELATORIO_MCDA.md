# Relatório do agente MCDA

Data: 1/12/2026. Pasta: `05_mcda/`. Escopo: módulo de análise multicritério, insumos provisórios e demonstração para o Rio de Janeiro (3304557), 22 medidas na escala base.

**Aviso geral.** A demonstração testa o encadeamento MACC → MCDA → SMAA. As notas C3–C6, os perfis de peso, os limiares de preferência e as distribuições do Monte Carlo são provisórios ou ilustrativos. Nenhum número abaixo é resultado da tese, e nenhum julgamento de especialista foi usado ou simulado.

## 1. O que foi entregue

| Arquivo | Conteúdo |
|---|---|
| `mcda.py` | Módulo importável (numpy e pandas): `ahp_pesos`, `promethee2`, `topsis`, `smaa`, `monte_carlo_macc`, `kendall_tau`, mais `amostrador_pesos_simplex`, `amostrador_pesos_perfil`, `decomposicao_custo` e `posicoes` |
| `01_montar_insumos.py` | Gera `matriz_desempenho.csv` e `perfis_pesos.csv` |
| `matriz_desempenho.csv` | 22 medidas; C1 e C2 do modelo v1; C3–C6 ordinais 1–5 com `justificativa_Cx`, `fonte_Cx` e `status` = "provisório" |
| `perfis_pesos.csv` | Pesos iguais e três perfis, todos com `status` = "ilustrativo — não elicitado" |
| `02_demo_rio.py` | Demonstração; grava em `saidas/` |
| `test_mcda.py` | 16 testes (pytest ou `python test_mcda.py`) |
| `saidas/` | 10 CSV e 2 figuras PNG (lista na seção 6) |

Para reproduzir, dentro de `05_mcda/`: `python 01_montar_insumos.py`, `python 02_demo_rio.py`, `python -m pytest test_mcda.py`. Semente fixa (20261201).

`T2` e `MED` são lidos de `03_modelagem/scripts/04_planilhas_metodos_e_modelo.py` por análise sintática (`ast`), sem executar o script, porque ele regrava planilhas de outro agente.

## 2. Métodos implementados

- **AHP**: autovetor principal, λmax, IC = (λmax − n)/(n − 1), RC = IC/IR com os índices aleatórios de Saaty (n = 1 a 15). Rejeita matriz não recíproca.
- **PROMETHEE II**: funções de preferência usual, linear (limiares q e p) e em V (limiar p), na unidade de cada critério. Devolve fluxos positivo, negativo e líquido (divididos por m − 1), a matriz π e as posições.
- **TOPSIS**: normalização vetorial; aceita MAC negativo.
- **SMAA**: recebe um amostrador de matriz (ou matriz fixa), um amostrador de pesos e um método qualquer que devolva pontuação. Devolve a aceitabilidade por posição b(i, r), os pesos centrais e a posição média. Pesos uniformes no simplex (Dirichlet(1)) ou em torno de um perfil (Dirichlet(concentração × perfil)). Empates são desfeitos ao acaso.
- **Kendall**: tau-b, com correção de empates.
- **Monte Carlo da MACC**: ver seção 3.

## 3. Premissas e o que é provisório

### 3.1 Matriz de desempenho
- **C1 (MAC, R$/tCO2e, minimizar) e C2 (abatimento, tCO2e/ano, maximizar)**: Tabela 2 do Relatório Final MACC Rio 2030, escala base, como está no modelo v1. C2 usa só o abatimento anual; tempo de implantação e lock-in, previstos na planilha de métodos, não entram.
- **C3–C6 (ordinais 1–5, maximizar)**: atribuídas por mim, pela lógica de cada medida e por literatura geral, com uma linha de justificativa por nota. Todas com `status` = "provisório". Serão substituídas por indicadores e pelo painel.
- Decisões que pesam no resultado e merecem revisão:
  - C3 foi lido estritamente como MP2,5/NOx. Por isso o esgotamento sanitário recebeu 2, embora seu ganho de saúde pela via hídrica seja grande. Se o critério for ampliado para saúde em geral, a nota sobe.
  - C6 combina a coluna de competência de `MED` com a ordem de grandeza do investimento deduzida da escala da medida. Não há CAPEX nem receita municipal na conta.

### 3.2 Perfis de peso (ilustrativos, não elicitados)

| Perfil | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---|---|---|---|---|---|
| Pesos iguais | 1/6 | 1/6 | 1/6 | 1/6 | 1/6 | 1/6 |
| Restrição orçamentária | 0,35 | 0,15 | 0,10 | 0,10 | 0,05 | 0,25 |
| Saúde e equidade | 0,10 | 0,10 | 0,30 | 0,30 | 0,10 | 0,10 |
| Descarbonização máxima | 0,15 | 0,45 | 0,10 | 0,10 | 0,10 | 0,10 |

Os três perfis nomeados estavam em branco na planilha de métodos. Os valores acima são meus, só para exercitar o método.

### 3.3 Funções de preferência do PROMETHEE (provisórias)
- C1 e C2: linear, com p igual à amplitude P10–P90 da carteira e q = 5% de p. Em números: C1, q = R$ 1.219/t e p = R$ 24.371/t; C2, q = 3.611 t e p = 72.218 t. A escolha evita que os extremos (backup de data centers, R$ 63.659/t; Lixo Zero, 601 mil t) estiquem a escala.
- C3–C6: em V com p = 4 (amplitude da escala).
- Os limiares devem ser definidos com o painel. O tau é sensível a eles (seção 4.2).

### 3.4 Monte Carlo da MACC (provisório)
A Tabela 2 só traz MAC e abatimento, sem CAPEX, OPEX ou economia de energia. Para propagar incerteza sem as fichas, usei um modelo reduzido:

- Custo líquido anual C0 = MAC × abatimento, escrito como C0 = K0 − E0, com K0 = custo anualizado de capital e E0 = economia anual de energia.
- Regra de decomposição, inventada para a demonstração: se MAC < 0, K0 = |C0| e E0 = 2|C0|; se MAC ≥ 0, E0 = 0,5 C0 em transportes e energia e 0,1 C0 nos demais setores, com K0 = C0 + E0.
- Distribuições:
  - taxa de desconto: Uniforme(6%, 10%), comum a todas as medidas; taxa de referência 8% (não conferi a taxa usada no relatório do Rio);
  - fator de preço de energia: Triangular(0,7; 1; 1,3), comum a todas as medidas;
  - fator técnico: Triangular(0,8; 1; 1,2), independente por medida; multiplica o abatimento e a economia de energia;
  - vida útil: 20 anos para todas.
- MAC = [K0 × FRC(r)/FRC(8%) − E0 × fator de preço × fator técnico] ÷ (abatimento × fator técnico). No ponto central, reproduz a Tabela 2 (há teste).

`monte_carlo_macc` aceita as colunas `custo_capital_anual`, `economia_energia_anual` e `vida_util`; quando o agente TRANSFERENCIA entregar o CAPEX das fichas, a regra inventada sai sem mudar o código.

### 3.5 SMAA na demonstração
- C1 e C2: sorteios do Monte Carlo (10.000).
- C3–C6: cada nota sobe ou desce um nível com probabilidade 0,25 para cada lado, limitada a 1–5 (provisório).
- Pesos: uniformes no simplex (10.000 iterações) e, por perfil, Dirichlet com concentração 50 (5.000 iterações cada).
- Método: PROMETHEE II com os limiares do caso base.

### 3.6 Rateio do custo das medidas multipropósito
Sem o CAPEX das fichas, o rateio incide sobre o custo líquido anualizado total: MAC_f = f × MAC, para f = 100%, 50% e 25%, aplicado ao mesmo tempo a Morar Carioca (21), VLT (9) e esgotamento (20). A hipótese implícita é que, nessas três medidas de MAC positivo, o custo é essencialmente CAPEX. Limiares do PROMETHEE mantidos no caso base. É análise de sensibilidade, não resultado.

## 4. Resultados da demonstração (Rio, escala base)

### 4.1 Ordenação por MAC e por PROMETHEE II

| Medida | MAC (R$/t) | Pos. MAC | Iguais | Orçamentária | Saúde e equidade | Descarbonização |
|---|---|---|---|---|---|---|
| 13 Solário Carioca (FV) | −8.145 | 1 | 11 | 5 | 13 | 8 |
| 1 Expansão do BRT | −4.356 | 2 | 5 | 3 | 3 | 6 |
| 11 Ciclovias | −3.706 | 3 | 8 | 2 | 8 | 11 |
| 7 Eletropostos | −2.949 | 4 | 17 | 15 | 20 | 17 |
| 14 Iluminação LED | −2.518 | 5 | 13 | 10 | 14 | 15 |
| 18 Lixo Zero | 237 | 12 | 6 | 8 | 10 | 2 |
| 20 Esgotamento sanitário | 293 | 13 | 1 | 1 | 1 | 1 |
| 22 Reflorestamento | 388 | 14 | 2 | 6 | 9 | 7 |
| 4 Eletrificação do SPPO | 776 | 16 | 4 | 7 | 2 | 3 |
| 21 Morar Carioca | 4.664 | 18 | 3 | 12 | 4 | 5 |
| 9 VLT | 22.252 | 20 | 19 | 20 | 15 | 20 |
| 15 Backup a gás em data centers | 63.659 | 22 | 22 | 22 | 22 | 22 |

Tabela completa em `saidas/ranking_mac_vs_promethee.csv`; figura em `saidas/fig1_ranking_mac_vs_promethee.png`.

- O esgotamento sanitário fica em 1º nos quatro perfis (fluxo líquido 0,337 com pesos iguais), saindo do 13º lugar por MAC. O resultado vem do abatimento alto (213 mil t) somado às notas provisórias 5 em C4 e 4 em C5.
- Das cinco medidas mais baratas por MAC, só uma segue entre as cinco primeiras com pesos iguais (BRT), três no perfil orçamentário e nenhuma no de descarbonização.
- Eletropostos caem do 4º lugar para 15º–20º: MAC muito negativo, mas abatimento pequeno e notas baixas em C4 e C5.
- O backup a gás em data centers é último em todos os casos.

### 4.2 Tau de Kendall (ordem por MAC × ordem multicritério)

| Perfil | PROMETHEE II | PROMETHEE, função usual | TOPSIS | PROMETHEE × TOPSIS |
|---|---|---|---|---|
| Pesos iguais | 0,160 | 0,377 | 0,333 | 0,810 |
| Restrição orçamentária | 0,394 | 0,654 | 0,610 | 0,697 |
| Saúde e equidade | 0,091 | 0,212 | 0,186 | 0,818 |
| Descarbonização máxima | 0,247 | 0,342 | 0,446 | 0,766 |

- A concordância entre MAC e MCDA é baixa em todos os perfis (0,09 a 0,39) e maior no perfil orçamentário, como esperado.
- Entre 11 e 14 das 22 medidas mudam cinco ou mais posições.
- O tau depende da função de preferência: com a função usual sobe para 0,21–0,65, porque qualquer diferença de MAC passa a contar inteira. A escolha dos limiares é, portanto, uma decisão de método com efeito de primeira ordem.
- PROMETHEE II e TOPSIS concordam razoavelmente entre si (0,70 a 0,82).

### 4.3 Monte Carlo
- Intervalos de 5% a 95% do MAC, por exemplo: FV, −11.746 a −4.336; SPPO elétrico, 561 a 1.045; esgotamento, 236 a 366; VLT, 15.922 a 29.761 (R$/t). Resumo em `saidas/monte_carlo_macc_resumo.csv`.
- Nenhuma medida troca de sinal de MAC. A ordem por MAC quase não muda entre sorteios (tau mediano 0,99 contra a ordem base, mínimo 0,95).
- Essa estabilidade é em boa parte produto do modelo: os choques de preço e de taxa são comuns a todas as medidas e os MAC da Tabela 2 são muito espaçados. Com CAPEX real por medida a dispersão deve aumentar.

### 4.4 SMAA
Pesos uniformes no simplex, 10.000 iterações (`saidas/smaa_aceitabilidade_pesos_uniformes.csv`, `saidas/fig2_smaa_aceitabilidade.png`):

| Medida | b(1º lugar) | Entre as 5 primeiras | Posição média |
|---|---|---|---|
| 20 Esgotamento sanitário | 49,7% | 83,0% | 3,0 |
| 22 Reflorestamento | 10,5% | 54,0% | 5,8 |
| 1 Expansão do BRT | 8,6% | 53,1% | 5,5 |
| 4 Eletrificação do SPPO | 8,3% | 51,4% | 6,4 |
| 21 Morar Carioca | 6,0% | 50,1% | 6,5 |
| 13 Solário Carioca (FV) | 2,2% | 23,0% | 9,1 |
| 15 Backup a gás em data centers | 0,0% | 0,1% | 21,1 (último em 72%) |

- Onze medidas têm aceitabilidade de 1º lugar acima de 1%; as outras onze praticamente nunca lideram.
- Pesos centrais (`saidas/smaa_pesos_centrais.csv`) mostram que tipo de decisor leva cada medida ao topo: FV exige C1 ≈ 0,44; Lixo Zero, C2 ≈ 0,43; SPPO e BRT elétricos, C3 ≈ 0,40–0,45; Morar Carioca e reflorestamento, C5 ≈ 0,29–0,33; BRS e ciclovias, C6 ≈ 0,32–0,35. O esgotamento lidera com pesos próximos do centro do simplex.
- Por perfil (`saidas/smaa_por_perfil.csv`), a aceitabilidade de 1º lugar do esgotamento é 79% (iguais), 47% (orçamentária), 36% (saúde e equidade) e 91% (descarbonização). No perfil orçamentário, BRT (20%) e FV (11%) disputam o topo; em saúde e equidade, BRT (20%) e SPPO elétrico (14%).

### 4.5 Rateio do custo (sensibilidade)

| Medida | Fração ao carbono | MAC (R$/t) | Pos. MAC | Iguais | Orçamentária | Saúde e equidade | Descarbonização |
|---|---|---|---|---|---|---|---|
| 21 Morar Carioca | 100% | 4.664 | 18 | 3 | 12 | 4 | 5 |
| | 50% | 2.332 | 18 | 2 | 11 | 4 | 5 |
| | 25% | 1.166 | 17 | 2 | 11 | 4 | 5 |
| 9 VLT | 100% | 22.252 | 20 | 19 | 20 | 15 | 20 |
| | 50% | 11.126 | 20 | 17 | 20 | 14 | 19 |
| | 25% | 5.563 | 19 | 15 | 18 | 13 | 17 |
| 20 Esgotamento | 100% | 293 | 13 | 1 | 1 | 1 | 1 |
| | 50% | 146,5 | 12 | 1 | 1 | 1 | 1 |
| | 25% | 73,25 | 12 | 1 | 1 | 1 | 1 |

- Na ordem por MAC o rateio quase não tem efeito: cada medida ganha no máximo uma posição, porque os MAC vizinhos estão longe. Mesmo com 25% do custo, VLT e Morar Carioca continuam com MAC positivo e alto.
- No PROMETHEE o efeito é maior para o VLT (até 4 posições com pesos iguais) e pequeno para o Morar Carioca, que já estava no topo pelos cobenefícios.
- O tau entre MAC e PROMETHEE praticamente não muda (0,160 → 0,143 com pesos iguais; `saidas/sensibilidade_rateio_capex_tau.csv`).
- Leitura provisória: o que reposiciona as medidas multipropósito é a contagem dos cobenefícios nos critérios C3–C5, não o rateio do custo.

## 5. Testes

`python -m pytest test_mcda.py`: **16 testes, todos passam** (também roda como script).

- PROMETHEE II: exemplo de 3 alternativas e 2 critérios calculado à mão (função linear com q = 10, p = 50 e função usual), com π, fluxos positivo, negativo e líquido conferidos; exemplo em V à mão; soma zero dos fluxos líquidos, inversão de sentido e dominância.
- AHP: matriz consistente dá RC = 0 e recupera os pesos; matriz 3×3 clássica na escala de Saaty [[1, 1/3, 5], [3, 1, 7], [1/5, 1/7, 1]] dá λmax = 3,0649, IC = 0,0324, RC = 0,0559 e pesos (0,279; 0,649; 0,072), conferidos também pela fórmula fechada de λmax para n = 3; matriz 4×4 com RC = IC/0,90; rejeição de matriz não recíproca.
- TOPSIS: caso de dominância (proximidade 1 e 0) e caso de um critério à mão.
- SMAA: linhas e colunas somam 1; reprodutibilidade por semente; alternativa dominante tem b(1º) = 1; pesos centrais somam 1.
- Kendall: casos à mão, com empates, e conferência com `scipy.stats.kendalltau`.
- Monte Carlo: ponto central reproduz a referência; faixas das distribuições; semente.

## 6. Arquivos em `saidas/`

`ranking_mac_vs_promethee.csv`, `kendall_tau.csv`, `promethee_fluxos_pesos_iguais.csv`, `funcoes_preferencia_demo.csv`, `monte_carlo_macc_resumo.csv`, `smaa_aceitabilidade_pesos_uniformes.csv`, `smaa_pesos_centrais.csv`, `smaa_por_perfil.csv`, `sensibilidade_rateio_capex.csv`, `sensibilidade_rateio_capex_tau.csv`, `fig1_ranking_mac_vs_promethee.png`, `fig2_smaa_aceitabilidade.png`. Todos os CSV em UTF-8 com BOM e com coluna `status`.

## 7. Limitações e pendências

1. C3–C6 são notas minhas, sem indicador nem painel. O 1º lugar do esgotamento depende delas.
2. Pesos dos perfis e limiares de preferência não foram elicitados.
3. O Monte Carlo usa uma decomposição de custo inventada; precisa do CAPEX, do OPEX e da economia de energia das fichas do Anexo III (entrega do agente TRANSFERENCIA). A taxa de desconto de referência do relatório do Rio não foi conferida.
4. O rateio incide sobre o custo líquido total, não sobre o CAPEX, pelo mesmo motivo.
5. A demonstração usa a escala base do Rio. Os dados v2 e os outros municípios ainda não foram ligados ao módulo.
6. Não alterei a aba `Perfis_de_peso` de `02_metodos/Metodos_do_estudo.xlsx`, que pertence a outro agente; os perfis ilustrativos estão só em `perfis_pesos.csv`.
