> **Nota (v2.1, dez/2026):** este relatório descreve o v2 antes das correções da verificação. As mudanças posteriores (esgoto do Rio pelo Censo, porte mínimo, alocação do teto, teto substituto) e os números atualizados estão no README, seção "Versão 2.1".

# Relatório do agente INTEGRADOR — modelo v2 integrado

Data: 01/12/2026. Pastas escritas: `03_modelagem/v2/`, `06_ferramenta/`, `README.md` e, pelo `validacao.py` do agente VALIDACAO, `04_validacao/saidas/comparacao_v2*.csv`. As saídas do v1 não foram alteradas nem regeradas.

**Aviso geral.** Tudo aqui é provisório. Os indicadores de estoque são proxies, a elegibilidade por arquétipo é herdada do v1 sem revisão, o MAC é o do Rio e os insumos do MCDA são ilustrativos. Nenhum número deste relatório é resultado da tese.

## 1. Números principais

| Item | v1 | v2 |
|---|---|---|
| Municípios | 5.538 | 5.570 (todos os do Censo 2022) |
| Variáveis da clusterização | 9 | 19 |
| Componentes principais (≥ 85%) | — | 10 (88,1%) |
| k | 7 | 8 |
| Silhueta | ~0,2 | 0,170 |
| Estabilidade (ARI médio, 100 bootstraps) | não medida | 0,896 (P5 = 0,733) — corrigido após a verificação |
| ARI K-means × Ward / × GMM | ~0,3–0,4 | 0,44 / 0,31 |
| Medidas calculáveis fora do Rio | 17 | 12 (10 pendentes) |
| Total nacional, escala base | 35,8 Mt | 30,4 Mt |
| Total nacional, teto do Scale-Up | — | 96,2 Mt (93,8 Mt descontando sobreposições) |

Total nacional v2 por setor (MtCO₂e/ano; inclui o Rio com as quantidades do relatório nas medidas pendentes e no esgoto):

| Setor | v1 base | v2 base | v2 teto | v2 teto líquido de sobreposições |
|---|---|---|---|---|
| Transportes | 5,84 | 6,04 | 30,10 | 28,30 |
| Energia estacionária | 0,97 | 1,02 | 3,82 | 3,82 |
| Resíduos | 18,32 | 18,30 | 54,99 | 54,71 |
| Saneamento (esgoto) | 10,64 | 4,98 | 6,93 | 6,93 |
| Saneamento e habitação (só Rio) | — | 0,02 | 0,23 | 0,01 |
| Soluções baseadas na natureza (só Rio) | — | 0,01 | 0,08 | 0,05 |
| **Total** | **35,78** | **30,37** | **96,15** | **93,82** |

Só com as 12 medidas calculáveis: 30,23 Mt (base) e 95,57 Mt (teto). Detalhe por medida em `saidas/macc_v2_nacional_por_medida.csv`.

## 2. Decisões tomadas e por quê

### 2.1 Base municipal (`01_base_municipal_v2.py` → `base_municipal_v2.csv`, 5.570 × 83)
- Chave: os 5.570 municípios de `censo_pib_oficial.csv`. Boa Esperança do Norte/MT (5101837) aparece no SEEG, na frota e no REGIC mas não no Censo, e ficou de fora.
- Indústria: `pct_vab_industria` de 2021 (extras) substitui o emprego industrial de 2010. O dado de 2010 ficou na base só para comparação.
- SEEG: ano 2025 (o mais recente), GWP-AR5. `emis_energia` inclui transportes, então a variável de perfil é `emis_energia − emis_transportes`.
- Valores não positivos em resíduos: 27 municípios têm disposição final ≤ 0 (24 deles com `emis_residuos` < 0). O dado bruto foi mantido. Nesses municípios (a) não há teto municipal de resíduos (`teto_seeg_disposicao_final` vazio) e (b) o perfil per capita usado na clusterização recebe a mediana per capita da UF. A hipótese de crédito de metano em sedes de aterro continua sem confirmação.
- IPPU ficou fora da clusterização: 5.546 municípios têm zero e 62% do setor não está alocado a municípios.
- Tipo de esgotamento: o JSON bruto do SIDRA (tabela 6805) traz as dez categorias, embora `censo_pib_oficial.csv` só traga a rede. Derivei `pct_esgoto_precario` (fossa rudimentar, vala, rio/lago/mar, outra forma, sem banheiro) e `pop_esgoto_precario` = população × % de domicílios. É provisório porque supõe o mesmo número de moradores por domicílio.
- REGIC em cinco classes (metrópole, capital regional, centro sub-regional, centro de zona, centro local).
- Dicionário de colunas com fonte e status em `base_municipal_v2_dicionario.csv`.

### 2.2 Arquétipos (`02_arquetipos_v2.py`, `03_saidas_arquetipos_v2.py`)
- Mesmo método do v1: padronização, PCA até 85% da variância, K-means++ (n_init 20/50, semente 42), Ward e GMM para comparação, três índices para k = 4 a 12.
- Variáveis novas: emissões per capita de transportes, energia sem transportes, resíduos, agropecuária e uso da terra (em log1p); automóveis, motos, ônibus e caminhões por mil habitantes (winsorizados em P1–P99); classe REGIC.
- Estabilidade: 100 reamostragens com reposição; em cada uma o K-means é reajustado, todos os municípios são classificados pelo centróide mais próximo e mede-se o ARI contra a partição de referência.

| k | Silhueta | Calinski-Harabasz | Davies-Bouldin | ARI bootstrap (média) | ARI P5 | Maior grupo (mi hab) |
|---|---|---|---|---|---|---|
| 4 | 0,223 | 1.342 | 1,579 | 0,872 | 0,630 | 145,7 |
| 5 | 0,211 | 1.194 | 1,660 | 0,770 | 0,461 | 137,2 |
| 6 | 0,169 | 1.110 | 1,685 | 0,917 | 0,853 | 132,8 |
| 7 | 0,167 | 1.024 | 1,732 | 0,872 | 0,744 | 129,3 |
| **8** | **0,170** | 959 | **1,638** | **0,896** | 0,733 | 127,7 |
| 9 | 0,163 | 892 | 1,678 | 0,816 | 0,681 | 125,6 |
| 10 | 0,165 | 839 | 1,670 | 0,791 | 0,609 | 126,3 |
| 11 | 0,165 | 797 | 1,609 | 0,755 | 0,631 | 126,7 |
| 12 | 0,149 | 757 | 1,625 | 0,666 | 0,535 | 113,4 |

- **O que os índices preferem:** k = 4 (melhor silhueta, Calinski-Harabasz e Davies-Bouldin). A estabilidade é máxima em k = 6.
- **Escolha: k = 8.** Dentro da faixa 7–12 da proposta, é o k com melhor silhueta e melhor estabilidade, e o segundo melhor Davies-Bouldin (atrás de k = 11, que é bem menos estável e cria um grupo de 27 municípios). A silhueta segue baixa (0,17): os municípios formam um contínuo.

| Arquétipo | Nome (provisório) | Municípios | População (mi) | v1 predominante |
|---|---|---|---|---|
| A1 | Grandes centros urbanos e metrópoles | 614 | 127,6 | A1 |
| A2 | Polos industriais e do agronegócio, de renda alta e muito motorizados | 689 | 18,0 | A2 |
| A3 | Pequenas cidades do Sudeste e Sul com saneamento em rede | 694 | 6,4 | A3 |
| A4 | Municípios rurais do Sul, agropecuários e motorizados, sem rede de esgoto | 733 | 4,6 | A4 |
| A5 | Pequenas cidades de baixa renda em urbanização, saneamento parcial | 1.263 | 24,1 | A5 |
| A6 | Municípios rurais de baixa renda e saneamento precário | 942 | 14,3 | A6 |
| A7 | Fronteira agropecuária de baixa densidade e alta emissão de uso da terra | 506 | 5,8 | A7 |
| A8 | Enclaves de energia e indústria pesada, de alta emissão per capita | 129 | 2,3 | A4 |

Transição v1 → v2 (nº de municípios; `saidas/transicao_v1_v2_municipios.csv` e `..._populacao_mi.csv`):

| v1 \ v2 | A1 | A2 | A3 | A4 | A5 | A6 | A7 | A8 | Total |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 524 | 82 | 8 | 0 | 19 | 0 | 0 | 9 | 642 |
| A2 | 61 | 266 | 100 | 10 | 43 | 0 | 0 | 9 | 489 |
| A3 | 20 | 250 | 460 | 18 | 160 | 1 | 13 | 34 | 956 |
| A4 | 0 | 43 | 79 | 461 | 22 | 10 | 192 | 59 | 866 |
| A5 | 9 | 47 | 42 | 29 | 939 | 174 | 42 | 1 | 1.283 |
| A6 | 0 | 0 | 4 | 15 | 77 | 698 | 29 | 0 | 823 |
| A7 | 0 | 1 | 1 | 195 | 2 | 42 | 221 | 17 | 479 |
| sem v1 | 0 | 0 | 0 | 5 | 1 | 17 | 9 | 0 | 32 |

- **A1 não se dividiu.** 82% dos municípios e 95% da população do A1 do v1 continuam juntos no A1 do v2 (127,6 milhões de habitantes, 26 capitais). O maior grupo fica acima de 125 milhões para todo k de 6 a 11. O que as variáveis novas reorganizaram foi o restante: o A4 do v1 separou-se entre Sul motorizado (A4) e fronteira (A7), o A3 repartiu-se entre A2, A3 e A5, e surgiu o A8 (Cubatão, Paulínia, Corumbá).
- O A1 é heterogêneo: 159 municípios até 50 mil habitantes (quase todos periferias de arranjos populacionais) e 15 acima de 1 milhão (`saidas/A1_v2_por_porte.csv`). O REGIC entra como uma variável entre 19, e a periferia de um arranjo herda o nível do núcleo. Dividir o A1 exige outro desenho (segunda clusterização dentro do A1, ou peso maior para porte e hierarquia), que não fiz porque o pedido era repetir o método do v1.
- Os nomes foram dados por inspeção dos perfis medianos e ficam presos a um município-âncora por arquétipo no script.

### 2.3 Modelo de transferência (`macc_sintetica_v2.py`)
- Fórmula: `quantidade = estoque local × coeficiente`; `potencial = abatimento unitário × quantidade × elegibilidade`. O coeficiente é a quantidade do Rio dividida pelo estoque do Rio, então o Rio reproduz o relatório por construção.
- **Referência:** `potencial_base` usa as quantidades da escala base (Tabela 2) e é a coluna de referência (`potencial_tco2e_ano`), porque é o que o critério de aceite 1 pede e o que se compara com o v1. `potencial_teto` usa as quantidades do Scale-Up (Tabela 4). As duas colunas estão em `macc_sintetica_v2_municipios.csv`.
- Indicadores (os do relatório de transferência): `onibus` (BRS e SPPO), `automoveis` (eletropostos), `caminhoes` (VUCs), população urbana (táxis, ciclovias, bicicletas, LED), população (solar), RSU coletado (Lixo Zero e biometanização) e população em esgoto precário (esgotamento).
- **RSU coletado:** população com coleta × per capita do Rio (0,533 t/hab·ano, ou 1,46 kg/hab·dia, que inclui lixo público). O valor nacional de ~1,04 kg/hab·dia citado pelo agente TRANSFERENCIA é "de memória" e não foi usado. O per capita do Rio superestima os demais municípios; o teto do SEEG corrige parte disso.
- **Esgoto (id 20):** estoque = população em solução precária do Censo, que é o indicador coerente com o fator de 0,1422 t/hab·ano. Coeficiente do teto = 1 (todo o estoque). Coeficiente da base = 1.500.000 ÷ 2.161.506 = 0,694, a razão base/teto do próprio relatório, porque a quantidade do Rio não pode calibrar o coeficiente (é maior que o estoque do Censo). O limite superior "sem rede" fica em colunas à parte.
- **Rio, esgoto — exceção documentada, sem decisão:** `saidas/esgoto_rio_dois_valores.csv`.

| Valor no Rio | Base (t) | Teto (t) |
|---|---|---|
| Tabela 2 / Tabela 4 (1,5 mi e 2,16 mi hab) — usado na coluna principal | 213.305 | 307.373 |
| Estoque do Censo: 248.584 hab em solução precária | 24.531 | 35.350 |
| Limite superior: 316.772 hab sem rede | 31.260 | 45.046 |

  A escolha é do autor. Com o Rio pelo Censo, o esgoto nacional cai de 4,98 para 4,79 Mt (base) e de 6,93 para 6,65 Mt (teto).
- **Medidas pendentes (10):** BRT Euro VI, e-BRT, ônibus escolar, VLT, VLP, data centers, shore power, Purga Zero, Morar Carioca e reflorestamento. Só o Rio tem valor (quantidade do relatório); nos demais municípios o potencial fica vazio, ou zero quando o arquétipo não é elegível. O v1 escalava cinco delas pela população urbana, o que o relatório de transferência desaconselha.
- **Morar Carioca:** pendente. Nem os extras nem o JSON do SIDRA trazem domicílios em favelas (tabelas 9883/9884/9890).
- **Elegibilidade:** cada arquétipo v2 herda as regras S/C/N do arquétipo v1 predominante na tabela de transição (`mapeamento_elegibilidade_v1_v2.csv`, `elegibilidade_v2.csv`). O A8 herda do A4 com só 46% dos municípios vindos de lá, e o A2 do A2 com 39%: são os mapeamentos mais frágeis. Nenhuma regra nova foi criada.
- **Teto do SEEG por município** (só onde o dado é positivo): passageiros para as medidas 1–7 e 9–12, carga para a 8, disposição final para 18 e 19, efluentes domésticos para 20 e 21. Primeiro por medida, depois pela soma do subsetor, com redução proporcional. Solar e LED não têm teto: abatem eletricidade da rede, e o SEEG municipal não tem subsetor de consumo de eletricidade.

| Subsetor SEEG | Municípios limitados, base | Corte, base (Mt) | Municípios limitados, teto | Corte, teto (Mt) | Sem teto válido |
|---|---|---|---|---|---|
| Disposição final | 6 | 0,03 | 1.733 | 2,72 | 27 |
| Efluentes domésticos | 5 | 0,00 | 1.104 | 0,24 | 0 |
| Transporte de passageiros | 13 | 0,01 | 259 | 0,16 | 45 |
| Transporte de carga | 0 | 0 | 2 | 0,00 | 45 |

  No total, 24 municípios são limitados na base e 2.769 no teto (`saidas/tetos_seeg_municipios_limitados.csv`).
- **Sobreposições:** `potencial_teto_liquido_sobreposicoes` aplica as regras da Seção 5.1.2 como descritas pelo agente TRANSFERENCIA (e-BRT engloba o BRT; incremento dos eletropostos é dupla contagem com táxis; Lixo Zero engloba a base da biometanização; do Morar Carioca só o vetor elétrico; ajuste de horizonte do Refloresta só no Rio). É uma aproximação e não foi conferida com o relatório do Rio.

### 2.4 Checagens
- **Critério 1, Rio:** as 22 medidas reproduzem a Tabela 2 e a Tabela 4 com desvio máximo de 0,014% (`saidas/reproducao_rio_v2.csv`). Doze pelo estoque × coeficiente, nove pela quantidade do relatório (pendentes) e o esgoto pela exceção acima.
- **Critério 2, de cima para baixo com o SEEG 14 de 2025** (`saidas/checagem_top_down_SEEG14_v2.csv`):

| Grupo | Base (Mt) | Teto (Mt) | Emissões SEEG (Mt) | Base ÷ SEEG | Teto ÷ SEEG |
|---|---|---|---|---|---|
| Esgoto × efluentes domésticos | 4,98 | 6,93 | 25,28 | 20% | 27% |
| Resíduos (18 + 19) × disposição final | 18,30 | 54,99 | 62,65 | 29% | 88% |
| Transportes (1–12) × transportes | 6,04 | 30,10 | 228,06 | 3% | 13% |

  Nenhuma medida excede o subsetor. O teto de resíduos chega a 88% da disposição final, o que não é plausível como potencial; reflete o per capita do Rio e o método de compromisso de metano da ficha.
- **Critério 3:** Excel × Python em 8 municípios (os cinco de teste, Serra Talhada, São Paulo e Caieiras): diferença máxima de 5 × 10⁻¹³ %. JavaScript × Python nos 5.570 municípios e 22 medidas: diferença máxima de 0,007%.
- **Critério 4:** `recalc.py` na planilha: 28.459 fórmulas, zero erros.
- **Critério 5:** `test_mcda.py`: 16 testes passam.

### 2.5 Validação externa (`python 04_validacao/validacao.py --modelo ... --rotulo v2` e `v2_teto`)
Tabelas completas em `saidas/comparacao_v1_v2_controles.csv` e `saidas/comparacao_v1_v2_pares.csv`.

Potencial ÷ emissões do inventário local (deve ficar abaixo de 1):

| Município | Setor | v1 | v2 base | v2 teto |
|---|---|---|---|---|
| Fortaleza (2018) | Transportes | 0,043 | 0,033 | 0,171 |
| | Resíduos sólidos | 0,342 | 0,342 | **1,079** |
| | Efluentes | 0,188 | 0,053 | 0,076 |
| Recife (2017) | Transportes | 0,031 | 0,030 | 0,149 |
| | Resíduos sólidos | 0,357 | 0,357 | **1,127** |
| | Efluentes | 0,254 | 0,120 | 0,173 |
| Serra Talhada (2019) | Resíduos sólidos | **1,052** | **1,052** | **3,325** |
| | Efluentes | **1,096** | 0,681 | 0,982 |
| São Paulo (2023) | Resíduos + efluentes | 0,977 | 0,950 | **2,941** |
| Curitiba (2019) | Resíduos + efluentes | 0,457 | 0,445 | **1,193** |

Erro relativo frente ao potencial do plano:

| Município | Setor | v1 | v2 base | v2 teto |
|---|---|---|---|---|
| Fortaleza (plano 2030) | Transportes | −88% | −91% | −50% |
| | Energia estacionária | −98% | −98% | −91% |
| | Resíduos sólidos | −73% | −73% | −15% |
| | Efluentes | +226% | −9% | +32% |
| | Total | −86% | −89% | −60% |
| Recife (plano 2050) | Total | −92% | −93% | −76% |

τ de Kendall por medida: Fortaleza 0,22 (v1), 0,24 (v2 base), 0,33 (v2 teto); Recife 0,20, 0,33, 0,20. Com 6 a 9 pares, nada disso se distingue de zero.

Leitura:
- O ganho claro do v2 é o esgoto: o erro em Fortaleza cai de +226% para −9%, e Serra Talhada deixa de reprovar em efluentes.
- Linhas reprovadas no teste de razão (inventário de referência): 3 no v1, 1 no v2 base, 6 no v2 teto.
- **Resíduos não melhorou.** Em Serra Talhada a razão segue 1,05 na base, porque o estoque é o mesmo do v1 (população com coleta × per capita do Rio) e o teto do SEEG não corta: o SEEG atribui ao município 29,3 mil t de disposição final, contra 6,8 mil t do inventário local. O teto do SEEG garante consistência com o SEEG, não com os inventários municipais.
- O v2 teto aproxima-se dos planos em volume, mas à custa de exceder as emissões locais de resíduos em todos os controles. O teto de resíduos não deve ser lido como potencial.
- A subestimação em transportes e energia continua (−91% e −98% em Fortaleza na base), em parte por diferença de conceito entre plano e MACC (ver ressalvas do agente VALIDACAO) e em parte porque o v2 calcula menos medidas de transporte que o v1. Os pares de BRT e de trilhos não têm mais valor no v2.

### 2.6 MCDA integrado (`04_mcda_integrado_v2.py` → `mcda/`)
- Unidade: o agregado do arquétipo. C2 é a soma do `potencial_base` dos municípios do arquétipo; C1 é o MAC do Rio; C3–C6 são as notas provisórias do agente MCDA. Entram as medidas calculáveis com potencial no arquétipo: 12 em A1 e A2, 11 em A3, 10 em A5, 9 em A4 e A8, 5 em A6 e 4 em A7.
- Limiares como na demonstração do agente MCDA (linear com p = P90 − P10 da carteira do arquétipo e q = 5% de p; em V com p = 4).
- Resultado ilustrativo: o esgotamento fica em 1º no PROMETHEE II com pesos iguais nos oito arquétipos (7º a 9º por MAC nos arquétipos urbanos), ciclovias em 2º e solar em 3º na maioria. τ entre MAC e PROMETHEE com pesos iguais: 0,11 a 0,21 em A1–A5 e A8; −0,20 em A6 e −0,33 em A7, onde há só 5 e 4 medidas. No perfil orçamentário o τ sobe para 0,33–0,67.
- SMAA (3.000 iterações por arquétipo, pesos uniformes): aceitabilidade de 1º lugar do esgotamento de 27% (A1) a 66% (A7); solar entre 19% e 27%.
- **CAPEX das fichas no Monte Carlo:** K0 = CAPEX incremental unitário (ou o da tecnologia, quando a ficha não dá o incremental) × FRC(8%, vida útil); E0 = K0 − C0, obtido por resíduo para fechar com o MAC da Tabela 2. Funciona nas 12 medidas calculáveis (`mcda/decomposicao_custo_capex_fichas.csv`). Ressalvas: a taxa de 8% é a do agente MCDA e não foi conferida no relatório do Rio; E0 não vem da ficha; nas medidas 1 e 8 o CAPEX incremental é negativo e foi tratado como zero; em Morar Carioca e reflorestamento o CAPEX anualizado é menor que o custo anual, e a decomposição assumida seria usada (não entram, por serem pendentes).
- Como o MAC é igual em todo o país, a ordem por MAC só muda entre arquétipos pelas medidas elegíveis. A diferença entre arquétipos no PROMETHEE vem de C2 e do conjunto de alternativas.

### 2.7 Ferramenta
- `06_ferramenta/gerar_ferramenta_v2.py` gera a planilha e os `.json` da aplicação.
- `Modelo_MACC_sintetica_v2.xlsx`: abas Leia-me, Calculadora, Base_municipal, Biblioteca, Elegibilidade. Fórmulas com INDEX/MATCH, SUMIF, MIN e IF; fonte Arial; entradas em azul; célula C3 amarela para o código IBGE. A Biblioteca calcula os coeficientes a partir da linha do Rio e traz colunas de conferência com as Tabelas 2 e 4. A Calculadora mostra os dois valores do esgoto.
- `app_web_v2/`: `index.html`, `municipios.json` (5.570 linhas), `estados.json` (igual ao v1) e `modelo.json` (medidas, coeficientes, elegibilidade, nomes dos arquétipos e insumos do MCDA). Mesmo visual e estrutura do v1, com alternância entre escala base e teto, marca de corte pelo SEEG, a nota da exceção do Rio e o painel "Priorização multicritério" (ordem por MAC ao lado do PROMETHEE II com pesos iguais, com o aviso "pesos ilustrativos, notas provisórias"). O JavaScript refaz o modelo e o PROMETHEE II e confere com o Python nos oito arquétipos. Mudança técnica: as cores passaram a tokens em `:root` com dois blocos de tema escuro, no lugar de `light-dark()`. **Nada foi publicado.** Para abrir localmente: `python -m http.server` dentro da pasta.
- A planilha `02_metodos/Metodos_do_estudo.xlsx` não foi regerada (o script do v1 regrava também o modelo preliminar). As mudanças de método estão no README.

## 3. O que ficou provisório ou pendente

1. Dez medidas sem indicador nacional. A mais barata de resolver é o Morar Carioca (SIDRA 9883/9884/9890).
2. Decisão do autor sobre o esgoto do Rio (213.305 t da Tabela 2 ou 24.531 t pelo Censo), que implica rever a Ficha 14.
3. Per capita de RSU por município (SNIS/SINISA) no lugar do per capita do Rio; fator de resíduos por tipo de destino (aterro, lixão).
4. Elegibilidade por arquétipo: regras do v1 herdadas, nunca conferidas com as fichas; mapeamento frágil em A2 e A8.
5. A1 com 127,6 milhões de habitantes: não se dividiu.
6. Proxies de frota: frota registrada, não circulante; a fração de ônibus urbanos e de VUCs é a do Rio.
7. LED: o coeficiente do Rio reflete um parque já 85% convertido e subestima os demais municípios.
8. MAC sem regionalização de preços; sem funções de escala.
9. Sobreposições: regra aproximada, só no teto, sem conferência com a Seção 5.1.2.
10. `pop_esgoto_precario` usa a proporção de domicílios, não de moradores.
11. Municípios com disposição final ≤ 0 no SEEG (27): sem teto de resíduos; hipótese não confirmada.
12. MCDA: notas C3–C6, pesos, limiares e distribuições do Monte Carlo, todos provisórios; taxa de desconto de referência não conferida.
13. Validação: só dois controles com plano quantificado, ambos em A1; nenhum controle em A2–A4 e A6–A8 do v2.
14. Valores monetários: PIB em reais de 2021 e CAPEX em bases mistas (maioria 2025), sem deflator.
15. REGIC veio de cópia do Wayback Machine; conferir com o arquivo oficial.

## 4. Problemas encontrados nas entregas dos outros agentes

**DADOS**
- SEEG, frota e REGIC trazem 5.571 linhas; o Censo, 5.570. A diferença é Boa Esperança do Norte/MT.
- O relatório fala em 24 municípios com resíduos negativos; para o teto, o número relevante é 27 (disposição final ≤ 0).
- `censo_pib_oficial.csv` não traz o tipo de esgotamento, que está no JSON bruto. Não há tabela de favelas.
- PIB em reais correntes de 2021, não em R$ de 2025 como pede o contrato (o relatório avisa).

**TRANSFERENCIA**
- `indicador_estoque_local` cita colunas que não existem em nenhuma base (`rsu_coletado_t_ano`, `pop_sem_rede_esgoto`, `pop_urbana`); foram derivadas na base v2.
- Seis coeficientes vêm como texto ("1.000 ÷ onibus_Rio") e o coeficiente base do esgoto vem vazio. Recalculei todos a partir das quantidades e do estoque do Rio; os numéricos do CSV conferem.
- O relatório classifica o esgoto como "derivado das bases" com o indicador "sem rede"; com o tipo de esgotamento disponível, usei a população em solução precária, que o próprio relatório aponta como o indicador correto.
- Hipótese da seção 4 (a ficha teria aplicado ao Rio a distribuição nacional): no JSON do Censo, os domicílios do Brasil em fossa rudimentar, vala e rio/mar são 18,1%, 1,4% e 1,9%, contra 19,4%, 2,0% e 1,5% da ficha. São próximos, não idênticos; a ficha pode estar em moradores. No Rio, as mesmas categorias somam 3,8% dos domicílios (4,0% com "outra forma" e "sem banheiro").
- CAPEX: bases monetárias mistas; incremental negativo nas medidas 1 e 8 e ausente na 7; o do shore power é por berço e não por escala.
- Dois valores "de memória" (per capita de RSU e fatores do IPCC) não foram usados.

**MCDA**
- `matriz_desempenho.csv` traz C1 e C2 do v1 para o Rio; para os arquétipos montei a matriz em `mcda/matriz_desempenho_v2_por_arquetipo.csv`, sem alterar o arquivo original.
- A taxa de desconto de 8% do Monte Carlo não tem fonte.
- A nota C6 foi construída com a ordem de grandeza do investimento na escala do Rio; aplicada a um arquétipo rural, perde sentido.

**VALIDACAO**
- A coluna `arquetipo` de `controles.csv` é a do v1. No v2, Extrema está em A1 e Serra Talhada em A5.
- `validacao.py` lê só `potencial_tco2e_ano`; para validar o teto gerei uma cópia do CSV com o teto nessa coluna.
- O valor de efluentes de Serra Talhada segue provisório (linha rotulada "Coleta" no plano).
- Os inventários locais ficam bem abaixo do SEEG em resíduos (Serra Talhada: 6,8 mil t contra 29,3 mil t), o que limita o uso do SEEG como teto para o teste de razão.

**README do v1**
- Fala em 33 municípios sem dados; eram 32 do Censo mais Boa Esperança do Norte.

## 5. Como reproduzir

```
python 03_modelagem/v2/01_base_municipal_v2.py
python 03_modelagem/v2/02_arquetipos_v2.py          # lê k de k_escolhido_v2.json
python 03_modelagem/v2/03_saidas_arquetipos_v2.py
python 03_modelagem/v2/macc_sintetica_v2.py         # modelo, checagens e validacao.py (v2 e v2_teto)
python 03_modelagem/v2/04_mcda_integrado_v2.py
python 06_ferramenta/gerar_ferramenta_v2.py
python <skill xlsx>/scripts/recalc.py 06_ferramenta/Modelo_MACC_sintetica_v2.xlsx 180
```

## 6. Arquivos

| Arquivo | Conteúdo |
|---|---|
| `base_municipal_v2.csv`, `base_municipal_v2_dicionario.csv` | Base integrada e dicionário com fonte e status |
| `arquetipos_v2.csv` | Arquétipo v2 (e v1) por município, variáveis, Ward, GMM, CP1 e CP2 |
| `saidas/perfil_arquetipos_v2.csv`, `validacao_k_v2.csv`, `transicao_v1_v2_*.csv`, `A1_v2_por_porte.csv`, `pca_*.csv` | Perfis, índices e estabilidade, transição, PCA |
| `figuras/01_indices_validacao_v2.png`, `02_mapa_arquetipos_v2.png`, `03_pca_arquetipos_v2.png` | Figuras |
| `biblioteca_v2.csv`, `elegibilidade_v2.csv`, `mapeamento_elegibilidade_v1_v2.csv` | Parâmetros do modelo |
| `macc_sintetica_v2_municipios.csv` | Resultado: 5.570 × 22 linhas, base e teto, tetos, status e fonte |
| `saidas/macc_v2_*.csv`, `tetos_seeg_municipios_limitados.csv`, `checagem_top_down_SEEG14_v2.csv`, `reproducao_rio_v2.csv`, `esgoto_rio_dois_valores.csv` | Resumos e checagens |
| `saidas/comparacao_v1_v2_controles.csv`, `comparacao_v1_v2_pares.csv` | v1 × v2 nos controles |
| `mcda/*.csv`, `mcda/mcda_app.json` | MCDA por arquétipo |
