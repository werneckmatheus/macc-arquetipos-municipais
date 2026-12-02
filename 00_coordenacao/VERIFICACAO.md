# Verificação independente do modelo v2

Data: 01/12/2026. Agente VERIFICADOR. Não participei da construção e não alterei nenhum arquivo do estudo. Todos os números abaixo foram recalculados por mim a partir dos arquivos; nada foi copiado dos relatórios dos outros agentes. Scripts temporários em `/tmp/claude-0/ver/`; os scripts do estudo foram executados só numa cópia (`/tmp/claude-0/ver/copia/`).

## 1. Veredito por critério de aceite

| # | Critério | Veredito | Evidência |
|---|---|---|---|
| 1 | Rio reproduz a Tabela 2 (1%) | **PARCIAL** | As 22 medidas batem com o dict `T2`: desvio máximo na base 0,0000%; no teto (Tabela 4) 0,0144% (LED). Mas a reprodução é por construção: 11 medidas usam coeficiente calibrado no próprio Rio, 10 pendentes usam a quantidade do relatório embutida e o esgoto (id 20) só passa por uma exceção fixa. Aplicando ao Rio a regra que o modelo usa nos outros 5.569 municípios (estoque do Censo), o esgoto dá 24.531 t contra 213.305 t da Tabela 2 (−88,5%). Os dois valores estão registrados (`saidas/esgoto_rio_dois_valores.csv`, coluna `potencial_base_estoque_censo`, planilha Q40, nota na aplicação). |
| 2 | Soma nacional ≤ emissões do subsetor no SEEG | **PASSA** (com ressalvas) | Somas refeitas com `seeg_municipios.csv` (2025, soma dos 5.570 municípios): esgoto 4,975 / 6,926 Mt (base/teto) contra 25,280 Mt de efluentes domésticos; resíduos (18+19) 18,296 / 54,985 Mt contra 62,651 Mt de disposição final; transportes (1–12) 6,037 / 30,103 Mt contra 222,986 Mt (passageiros 101,930; carga 121,055). Nenhuma medida excede. Ressalvas na seção 3 (D2, D3). |
| 3 | Excel = Python = web (0,5%) nos 5 municípios | **PASSA** | Excel × Python: desvio máximo 4,5 × 10⁻¹³ % nos 5 municípios (e em mais 5 casos de borda). JavaScript × Python: 0 divergências acima de 0,5% em 5.570 × 22 × 2 valores; máximo 0,016% (arredondamento do JSON). Valores exibidos na tela iguais aos do CSV nas três larguras. |
| 4 | Zero erros de fórmula | **PASSA** | `recalc.py`: 28.459 fórmulas, 0 erros, em 10 recálculos com códigos válidos. Com código inexistente a planilha devolve 128 `#N/A` (D8). |
| 5 | MCDA: testes, PROMETHEE à mão, RC do AHP | **PASSA** | 16 testes passam. Exemplo 3×2 feito à mão confere (seção 2.5). AHP confere com a fórmula fechada da matriz 3×3. |
| 6 | Rotulagem; nenhum julgamento inventado | **PARCIAL** | Não encontrei julgamento de especialista nem peso "elicitado" inventado: pesos estão como "ilustrativo — não elicitado", notas C3–C6 como "provisório … atribuídas pelo agente MCDA, sem painel", e a aplicação mostra o aviso. Mas vários CSV com valores provisórios não têm `status` e/ou `fonte` (D5). |

## 2. Evidência por item verificado

### 2.1 Rio (3304557) × Tabela 2
Comando: `python3 /tmp/claude-0/ver/c1.py` (lê `macc_sintetica_v2_municipios.csv` e extrai `T2` do script do v1 com `ast`).
- Base: as 22 medidas com desvio 0,0000%. MAC idêntico ao `T2` nas 22.
- Teto × `abat_scaleup_tabela4_t`: máximo 0,0144% (id 14); id 2 dá 66.186 contra 66.184.
- Esgoto (id 20), dois valores: coluna principal 213.305 t (base) e 307.373 t (teto), com `qtd_base` = 1.500.000 hab embora `estoque_local` = 248.584 hab; pelo Censo 24.531 t e 35.350 t; limite "sem rede" 31.260 t e 45.046 t.

### 2.2 Somas nacionais e tetos
Comandos: `python3 /tmp/claude-0/ver/c2.py` e `c2b.py`.
- Reimplementei o modelo do zero (base + medidas + elegibilidade + tetos) e comparei com o CSV: diferença relativa máxima 1,3 × 10⁻¹⁵, mesmo padrão de vazios. Totais: 30,367 Mt (base), 96,154 Mt (teto), 93,816 Mt (teto líquido); só calculáveis 30,228 e 95,571 Mt. Conferem com o relatório.
- Por medida (base / teto, Mt): 3: 0,530 / 0,912; 4: 2,928 / 11,530; 6: 1,754 / 12,067; 7: 0,224 / 2,002; 8: 0,451 / 3,381; 11: 0,0855 / 0,0853; 12: 0,017 / 0,017; 13: 0,894 / 3,575; 14: 0,074 / 0,092; 18: 18,021 / 51,498; 19: 0,275 / 3,488; 20: 4,975 / 6,926.
- Por município, onde o SEEG do subsetor é positivo: 0 linhas com potencial acima das emissões, na base e no teto, por medida e pela soma do subsetor. O teto foi aplicado como dito (coluna de teto = emissão do SEEG quando > 0; vazia quando ≤ 0).
- Onde o SEEG é ≤ 0 não há teto e o potencial fica solto: 67 municípios, 207 linhas (D2).
- Municípios limitados: 24 na base, 2.769 no teto; corte 0,039 e 3,123 Mt. Confere.
- Sem teto algum: solar e LED. O solar excede a energia estacionária municipal do SEEG (energia − transportes) em 1.001 municípios na base e 1.488 no teto. A comparação é imperfeita (o SEEG municipal não aloca eletricidade da rede), mas mostra que essas duas medidas não têm freio.

### 2.3 Excel × Python × web
- Excel: `python3 /tmp/claude-0/ver/xl/run.py 1500602 3304557 5107925 3145208 4322400` (copia a planilha, troca `Calculadora!C3`, roda `recalc.py … 180`, lê com `data_only=True`).

| Município | Arq. | Total base Excel | Total base Python | Total teto Excel | Total teto Python |
|---|---|---|---|---|---|
| Altamira (1500602) | A7 | 14.877,57 | 14.877,57 | 38.753,67 | 38.753,67 |
| Rio de Janeiro (3304557) | A1 | 1.169.980,00 | 1.169.980,00 | 3.855.068,86 | 3.855.068,86 |
| Sorriso (5107925) | A2 | 19.890,98 | 19.890,98 | 63.035,05 | 63.035,05 |
| Nova Serrana (3145208) | A1 | 13.557,96 | 13.557,96 | 37.114,63 | 37.114,63 |
| Uruguaiana (4322400) | A2 | 15.042,88 | 15.042,88 | 53.416,09 | 53.416,09 |

  Medida a medida, base e teto, e elegibilidade: nenhuma divergência. Casos de borda também conferem: Duque de Caxias (sem teto de resíduos), Limoeiro do Ajuru (transporte zero no SEEG), Riachinho, São Paulo, Fernando de Noronha.
- JavaScript: `node /tmp/claude-0/ver/web/full.js` extrai o bloco `CALC-INICIO…CALC-FIM` do `index.html` e roda nos 5.570 municípios: 245.080 comparações, máximo 0,016% (Morro Grande, id 20), nenhuma acima de 0,5%. Totais JS dos cinco municípios iguais aos da tabela acima.
- Navegador (Playwright/Chromium, `node /tmp/claude-0/ver/web/ui.js`), em 1280, 720 e 400 px:
  - Carrega e abre no Rio. Único erro de console: falha ao buscar Google Fonts (o ambiente de teste não tem rede; ver D7). Nenhum erro de JavaScript.
  - Os cinco municípios, selecionados pelos botões: nome, arquétipo, 22 linhas da tabela (base e teto) e os indicadores do topo iguais ao CSV (0 divergências em 30 combinações). MAC médio e % de competência municipal conferem com `macc_v2_totais_por_municipio.csv`.
  - Alternância base/teto: muda `aria-pressed`, a nota, os indicadores, a curva e a tabela.
  - Curva: 4 a 22 barras conforme o município. Mapa: desenha (≈500 tons distintos, marcador vermelho); clique em Brasília, Manaus e Porto Alegre seleciona o município certo; tooltip funciona. Busca por nome e endereço com `#código` funcionam.
  - Rolagem horizontal: nenhuma (`scrollWidth` = `clientWidth` em 1280, 720 e 400; nenhum elemento fora da tela). A 400 px a primeira tabela rola 2 px dentro do próprio contêiner.
  - Painel multicritério: posições por MAC e por PROMETHEE II exibidas para os cinco municípios iguais a `mcda/ranking_mac_vs_promethee_por_arquetipo.csv` (0 divergências); fluxos do JS iguais aos do Python (diferença < 5 × 10⁻⁷) nos oito arquétipos. Aviso "pesos ilustrativos, notas provisórias" visível.
  - Screenshots olhadas (em `00_coordenacao/screenshots/`): sem mojibake, sem painel vazio, tema escuro legível. Problemas visuais: D9.

### 2.4 Planilha
- 28.459 fórmulas, 0 erros. Abas: Leia-me, Calculadora (499 fórmulas), Base_municipal (27.850), Biblioteca (110), Elegibilidade.
- Colunas U e V da Biblioteca (modelo ÷ Tabela 2 e ÷ Tabela 4): 1,0000 em todas; máximo 1,00014 (LED, teto).
- Entradas em azul têm cabeçalho; não achei célula de entrada sem rótulo. Números fixos onde caberia fórmula: D8.
- Municípios sem teto válido aparecem como texto "sem teto" e a fórmula trata certo (conferido em Duque de Caxias e Limoeiro do Ajuru).

### 2.5 MCDA
- `python3 -m pytest -q test_mcda.py`: 16 passed.
- PROMETHEE II, exemplo 3×2 calculado à mão. Alternativas A, B, C. C1 = custo (minimizar, peso 0,6, linear com q = 50 e p = 250): 100, 200, 400. C2 = benefício (maximizar, peso 0,4, em V com p = 2): 3, 5, 4.
  - C1: P(A,B) = (100 − 50)/200 = 0,25; P(A,C) = 1 (300 > p); P(B,C) = (200 − 50)/200 = 0,75; os demais 0.
  - C2: P(B,A) = 2/2 = 1; P(C,A) = 1/2 = 0,5; P(B,C) = 1/2 = 0,5; os demais 0.
  - π(A,B) = 0,6 × 0,25 = 0,15; π(A,C) = 0,6; π(B,A) = 0,4; π(B,C) = 0,6 × 0,75 + 0,4 × 0,5 = 0,65; π(C,A) = 0,2; π(C,B) = 0.
  - φ⁺: A = (0,15 + 0,6)/2 = 0,375; B = (0,4 + 0,65)/2 = 0,525; C = 0,2/2 = 0,1.
  - φ⁻: A = (0,4 + 0,2)/2 = 0,3; B = 0,15/2 = 0,075; C = (0,6 + 0,65)/2 = 0,625.
  - φ: A = 0,075; B = 0,450; C = −0,525. Ordem B, A, C.
  - `mcda.promethee2` devolve exatamente [0,075; 0,45; −0,525] e posições [2, 1, 3]. O `promethee2` do JavaScript da aplicação devolve o mesmo.
- AHP, matriz [[1, 3, 5], [1/3, 1, 3], [1/5, 1/3, 1]]. À mão: λmax = 1 + (9/5)^(1/3) + (5/9)^(1/3) = 3,03851; IC = 0,019256; RC = IC/0,58 = 0,03320; pesos pela média geométrica (exata para n = 3) = 0,63699; 0,25828; 0,10473. `mcda.ahp_pesos` devolve λmax 3,038511, IC 0,019256, RC 0,033199 e os mesmos pesos. Matriz consistente [[1,2,4],[½,1,2],[¼,½,1]]: RC = 0, pesos 4/7, 2/7, 1/7.
- Matriz do v2 por arquétipo: C2 = soma do `potencial_base` do arquétipo (confere), C1 = MAC do Rio (confere), C3–C6 idênticos aos do agente MCDA. τ de Kendall recalculado com scipy confere com o CSV (0,11 a 0,21 em A1–A5 e A8; −0,20 em A6; −0,33 em A7; 0,33 a 0,67 no perfil orçamentário). Esgoto em 1º nos oito arquétipos; SMAA 27,6% (A1) a 65,7% (A7): conferem.

### 2.6 Rotulagem
- Varredura de todos os CSV de `03_modelagem/v2/`, `05_mcda/`, `04_validacao/` e `01_dados/processados/` por colunas `status` e `fonte`, e busca por "elicit", "especialista", "painel", "Delphi", "entrevista" em todo o estudo.
- Exigidos pelo contrato e conformes: `medidas_unitarias.csv` (fonte, status), `matriz_desempenho.csv` (fonte_C3…C6, status "provisório"), `perfis_pesos.csv` (status "ilustrativo — não elicitado"), `controles.csv` (fonte_url).
- Todos os CSV têm BOM UTF-8.
- Lacunas: D5.

### 2.7 Sanidade geral
- 5.570 municípios em `base_municipal_v2.csv`, `arquetipos_v2.csv` e no resultado (122.540 linhas = 5.570 × 22), sem duplicatas, códigos de 7 dígitos. SEEG, frota e REGIC têm 5.571 (a mais: 5101837, Boa Esperança do Norte, fora do Censo).
- Nenhum potencial negativo ou infinito. Vazios: 22.148 linhas, todas em medidas pendentes em arquétipo elegível.
- Todos os oito arquétipos têm municípios (614, 689, 694, 733, 1.263, 942, 506, 129); nenhum município sem arquétipo.
- Base municipal confere com as fontes processadas (frota, SEEG, Censo) e as colunas derivadas conferem com suas definições.
- Reprodutibilidade: rodei `01_base_municipal_v2.py`, `02_arquetipos_v2.py`, `03_saidas_arquetipos_v2.py` e `macc_sintetica_v2.py --sem-validacao` na cópia. `base_municipal_v2.csv`, `arquetipos_v2.csv`, `validacao_k_v2.csv`, `perfil_arquetipos_v2.csv`, `elegibilidade_v2.csv`, `biblioteca_v2.csv` e `macc_sintetica_v2_municipios.csv` saem idênticos (diferença numérica 0; 100% dos arquétipos iguais). Sementes fixas (42, 20261201, 7).
- Razões da validação externa recalculadas por mim a partir do CSV e de `controles.csv` conferem com o relatório (Fortaleza transportes 0,033 / 0,171; resíduos 0,342 / 1,079; Recife resíduos 0,357 / 1,127; Serra Talhada resíduos 1,052 / 3,325 e efluentes 0,681 / 0,982; São Paulo 0,950 / 2,941; Curitiba 0,445 / 1,193).

## 3. Defeitos

### Bloqueantes
Nenhum defeito impede usar o v2 como protótipo: o cálculo é reprodutível e as três implementações coincidem. O que impede tratar qualquer número como resultado está em "Importantes".

### Importantes

**D1. Esgoto do Rio: o critério 1 só passa por exceção fixa.** O modelo usa no Rio 1.500.000 habitantes (base) com um estoque local de 248.584. Pela regra geral do modelo, o Rio daria 24.531 t, 88,5% abaixo da Tabela 2. A exceção infla o total nacional do esgoto em 0,19 Mt (base) e 0,27 Mt (teto). Está documentada e sem decisão. Reproduzir: linha `codigo_ibge = 3304557`, `id_medida = 20` do CSV, colunas `estoque_local`, `qtd_base`, `potencial_base`, `potencial_base_estoque_censo`.

**D2. Potencial sem teto onde o SEEG é zero ou negativo.** 67 municípios têm potencial positivo em subsetor com emissão ≤ 0 no SEEG: 27 em resíduos (disposição final negativa; 0,459 Mt na base e 1,451 Mt no teto; inclui Duque de Caxias, Mauá, Petrolina, Caucaia, Cariacica), 40 em transporte de passageiros (emissão zero; 2,6 mil t na base, 11,7 mil t no teto) e 2 em carga. O relatório cita os 27 e os 45 "sem teto válido", mas o modelo atribui potencial a municípios em que a própria fonte do teto diz não haver emissão. Reproduzir: `c2.py`, bloco "por município".

**D3. Em 490 linhas o "teto" é menor que a "base".** `potencial_base > potencial_teto` em 274 municípios (ids 11: 259 linhas; 12: 158; 3: 37; 4: 19; 18: 15; 6: 2), soma de 14,8 mil t; no pior caso o teto é 41% da base. Causa: a redução proporcional do teto 2 é calculada separadamente em cada referência, e no teto as medidas grandes do subsetor espremem as pequenas. Aparece até no agregado: ciclovias somam 0,0855 Mt na base e 0,0853 Mt no teto. Ex.: Riachinho/TO (1718550), id 4: 231,9 t na base e 160,8 t no teto. Reproduzir: `r[r.potencial_base > r.potencial_teto + 1e-6]`. O total por município não é afetado (0 municípios com total base > total teto).

**D4. Elegibilidade incoerente com o porte, dentro do A1.** O A1 ("Grandes centros urbanos e metrópoles") tem 159 municípios com menos de 50 mil habitantes e 39 com menos de 20 mil (o menor, Lindolfo Collor/RS, com 6.248). Todos recebem "S" para VLT, VLP, BRT, e-BRT, data centers, hubs logísticos e bicicletas compartilhadas. Nas pendentes (VLT, VLP, BRT, data centers) isso ainda não gera número, mas nas calculáveis gera: os 39 municípios abaixo de 20 mil habitantes têm potencial positivo de hubs logísticos de caminhões elétricos e de bicicletas compartilhadas; os 159 somam 16,6 mil t em hubs e 12,9 mil t em BRS. O A1 também contém 11 municípios classificados como "centro local" no REGIC. Além disso, "Reflorestamento de Mata Atlântica" está "S" nos oito arquétipos, inclusive na fronteira amazônica (A7), e o mapeamento herdado cobre menos de metade dos municípios em A2 (38,6%), A7 (43,7%) e A8 (45,7%). O relatório cita A2 e A8, não o A7. Reproduzir: `c2b.py` e o último bloco de quantificação.

**D5. CSV com valores provisórios sem `status` e/ou `fonte`.** O contrato pede as duas colunas em todo valor estimado ou provisório.
- Sem nenhuma das duas: `saidas/macc_v2_totais_por_municipio.csv` (totais e MAC médio por município), `arquetipos_v2.csv` (o nome do arquétipo é provisório, e isso só está dito no perfil), `saidas/checagem_top_down_SEEG14_v2.csv`, `saidas/reproducao_rio_v2.csv`, `saidas/tetos_seeg_municipios_limitados.csv`, `saidas/comparacao_v1_v2_pares.csv`, `04_validacao/saidas/comparacao_*_pares.csv`.
- Com `status` mas sem `fonte`: `saidas/macc_v2_nacional_por_medida.csv`, `…_por_setor.csv`, `…_resumo_por_arquetipo.csv`, `…_arquetipo_medida.csv`, `perfil_arquetipos_v2.csv`, `mcda/ranking_…`, `mcda/kendall_…`, `mcda/smaa_…`, `mcda/decomposicao_custo_capex_fichas.csv` (a taxa de 8% não tem fonte), `mcda/funcoes_preferencia_por_arquetipo.csv`, todas as saídas de `05_mcda/saidas/` e `perfis_pesos.csv`.
- No CSV principal, as 33.542 linhas de medida pendente em arquétipo não elegível (potencial = 0) levam o status "pendente — sem indicador", embora o zero venha da elegibilidade.

**D6. Afirmações dos relatórios que não reproduzi.**
- Relatório, seção 1: "Estabilidade 0,90 (P5 = 0,81)". A tabela de índices do mesmo relatório e `validacao_k_v2.csv` dão, para k = 8, média 0,896 e P5 = 0,733. São duas rodadas de bootstrap com sementes diferentes (a do JSON de metadados dá 0,902 e 0,807); o relatório mistura as duas sem avisar.
- Relatório, 2.2: k = 8 teria "o segundo melhor Davies-Bouldin (atrás de k = 11)" na faixa 7–12. É o terceiro: k = 11 tem 1,609, k = 12 tem 1,625, k = 8 tem 1,638.
- Relatório, 2.4: "Doze pelo estoque × coeficiente, nove pela quantidade do relatório (pendentes) e o esgoto". O correto é 11, 10 e 1.
- Relatório, 2.4: JavaScript × Python com "diferença máxima de 0,007%". Medi 0,016%. Não muda o veredito.
- README: "o estoque [do esgoto] passou a ser a população em solução precária do Censo, não mais a referência fixa de 1,5 milhão". No Rio a coluna principal ainda usa 1,5 milhão.
- Todo o resto que conferi bate: totais por setor e por medida, tabela de transição v1 → v2, populações por arquétipo, PCA (10 componentes, 88,1%), silhueta 0,170, ARI × Ward 0,44 e × GMM 0,31, tetos (24 e 2.769), validação externa, MCDA.

### Menores

**D7. A aplicação depende do Google Fonts e não tem `<!doctype html>`.** Sem rede aparece um erro de console e as fontes caem para Georgia e a fonte do sistema. Servida por `python -m http.server`, a página roda em modo de compatibilidade (`document.compatMode = BackCompat`). O layout não quebrou nos testes.

**D8. Planilha.** (a) Código IBGE inexistente em C3 gera 128 `#N/A` sem mensagem ao usuário. (b) `Biblioteca!C28` é apresentada como entrada (município de calibração), mas as fórmulas da coluna J usam o literal 3304557: trocar C28 muda a exceção e não a calibração. (c) `Biblioteca!L21` = 1 e as quantidades fixas das colunas M e N são números digitados, coerentes com a exceção documentada. (d) A planilha não traz o teto líquido de sobreposições nem o MCDA, só a aplicação e os CSV.

**D9. Visual da aplicação.** (a) No Rio a 1280 px, o rótulo "−8.145" da barra cortada do solar fica parcialmente coberto pelas barras vizinhas (lê-se "3.145"); ver `det_1280_3304557_b_curva.png`. A 400 px e em Altamira aparece inteiro. (b) A 400 px o gráfico de inclinação corta os nomes ("Eletrificação dos ô…", "Eletrificação de tá…"), o que dificulta distinguir medidas; ver `det_400_3304557_t_slope.png`. (c) A 400 px, em algumas linhas da tabela o quadrado de cor fica sozinho na linha acima do nome. (d) O indicador "Competência exclusivamente municipal" inclui medidas "Municipal (concessão)" e "Municipal (consórcio fora de A1)"; o número confere com o Python, o rótulo é que promete mais.

**D10. Teto de resíduos sem sentido físico.** No teto, Lixo Zero sozinho equivale a 82% da disposição final nacional do SEEG e resíduos (18+19) a 88%; excede o inventário local em todos os controles (até 3,3 vezes em Serra Talhada). Está avisado no relatório e no README, mas a aplicação mostra esse número sem aviso específico na alternância "Teto do Scale-Up".

**D11. Solar e LED sem nenhum teto.** Ver 2.2.

## 4. O que não consegui verificar

- As Tabelas 2 e 4 e as fichas do Anexo III do Relatório MACC Rio 2030: o PDF não está no estudo. Conferi contra o dict `T2` do v1 e contra as colunas `abat_*_tabela*` de `medidas_unitarias.csv`, não contra a fonte primária. Vale para quantidades, abatimentos unitários, MAC, CAPEX e vida útil.
- A extração dos dados brutos (SEEG, SENATRAN, SIDRA, REGIC): conferi que a base v2 bate com os arquivos processados, não que os processados batem com os brutos.
- As regras de sobreposição (`potencial_teto_liquido_sobreposicoes`) contra a Seção 5.1.2 do relatório do Rio.
- Os valores dos inventários e planos em `controles.csv` contra os PDFs de origem.
- O comportamento da aplicação com a fonte da web carregada (o ambiente de teste não tem acesso ao Google Fonts) e em outros navegadores além do Chromium.
- A planilha no Excel propriamente dito: o recálculo foi feito pelo LibreOffice, via `recalc.py`.
- `04_mcda_integrado_v2.py` e `gerar_ferramenta_v2.py` não foram reexecutados; conferi as saídas deles contra recálculos meus.
- A plausibilidade das notas C3–C6: são do agente MCDA, rotuladas como provisórias; não há contra o que conferir.

## 5. Screenshots

Em `00_coordenacao/screenshots/`: páginas inteiras `app_<largura>_<código>_<base|teto>.png` (1280 para os cinco municípios; 720 e 400 para Rio e Altamira), `app_1280_rio_escuro.png`, e recortes por painel `det_<largura>_<código>_<b|t>_<topo|curva|lateral|slope|tabela|mctab>.png`.
