# Estudo de doutorado — Integração MACC, MCDA e arquétipos municipais

> **Protótipo exploratório.** Resultados provisórios de uma tese de doutorado em andamento (PPE/COPPE/UFRJ); não usar como estimativa oficial.
>
> **Aplicação web:** a pasta `docs/` é publicada pelo GitHub Pages. Para rodar localmente: `python -m http.server` dentro de `docs/`.
>
> **Arquivos fora do repositório** (grandes demais): os dados brutos do SEEG, SENATRAN, REGIC e SIDRA (`01_dados/brutos/novos/`, fontes em `01_dados/RELATORIO_DADOS.md`) e o resultado por município e medida (`03_modelagem/v2/macc_sintetica_v2_municipios.csv`, gerado por `python 03_modelagem/v2/macc_sintetica_v2.py`). Dois CSV grandes estão compactados (`.csv.gz`); o pandas os lê direto.

Estrutura de trabalho da tese, com uma primeira modelagem exploratória (nov/2026).

## Pastas

| Pasta | Conteúdo |
|---|---|
| `01_dados/brutos` | Dados de origem, sem alteração |
| `01_dados/processados` | `base_municipal_preliminar.csv`: base integrada dos 5.570 municípios |
| `02_metodos` | `Metodos_do_estudo.xlsx`: etapas, variáveis, medidas e regras de elegibilidade, arquétipos, critérios MCDA e perfis de peso |
| `03_modelagem` | Scripts, saídas (`Arquetipos_preliminar.xlsx`, CSV por município) e figuras da clusterização |
| `04_validacao` | Municípios de controle (a fazer) |
| `05_mcda` | Matriz de desempenho, AHP, PROMETHEE II e SMAA (a fazer) |
| `06_ferramenta` | `app_web/`: aplicação interativa (escolha o município e veja arquétipo, MACC sintética e mapa; abrir com um servidor local, ex. `python -m http.server`). `Modelo_MACC_sintetica_preliminar.xlsx`: calculadora de MACC sintética por código IBGE, já com potencial e MAC das 22 medidas do Rio (Tabela 2 do Relatório Final) |
| `07_textos` | Proposta, artigos e capítulos |

## Como reproduzir

Na pasta `03_modelagem/scripts`, em ordem (Python 3 com pandas, scikit-learn, matplotlib, openpyxl e pyreadr):

1. `01_base_municipal.py`: integra as bases
2. `02_arquetipos.py`: PCA, K-means++/Ward/GMM e índices de validação (k definido em `saidas/k_escolhido.json`)
3. `03_saidas_arquetipos.py`: perfis, nomes, figuras e planilha dos arquétipos
4. `04_planilhas_metodos_e_modelo.py`: planilha de métodos e modelo de MACC sintética
5. `05_macc_sintetica.py`: roda o modelo para todos os municípios (CSV por município e por arquétipo), faz a checagem contra o SEEG e desenha curvas de exemplo

## Resultados da rodada exploratória

- 5.538 municípios classificados em 7 arquétipos. O Rio de Janeiro está em A1 (grandes centros urbanos).
- Os índices estatísticos favorecem 4–5 grupos. k = 7 foi escolhido por interpretabilidade, dentro da faixa da proposta.
- A silhueta é baixa (~0,2): os municípios formam um contínuo. Isso reforça a validação externa (H2).
- A concordância entre métodos é moderada (índice de Rand ajustado ~0,3–0,4). Os grupos ainda não são estáveis.
- A1 reúne ~640 municípios e ~130 milhões de habitantes. Deve se dividir com SEEG, frota e REGIC.
- MACC sintética (escala linear a partir da escala base do Rio, 17 das 22 medidas): soma nacional de ~35,8 MtCO₂e/ano, dominada por resíduos (18,3 Mt) e esgotamento sanitário (10,6 Mt). Não usar como resultado: é um teste do encadeamento.
- Checagem de cima para baixo (`saidas/checagem_top_down_SEEG.csv`): o esgotamento equivale a ~42% das emissões de efluentes domésticos do SEEG (25,2 Mt em 2024) e o Lixo Zero a ~29% das emissões de aterros (63,1 Mt). A primeira versão escalava o esgoto pela população sem rede do Censo e dava 50 Mt, o dobro das emissões do subsetor; a referência passou a ser o projeto do Rio (1,5 milhão de habitantes atendidos).
- Consequência dessa correção: no próprio Rio, o esgoto sintético (45 mil t) fica abaixo da Tabela 2 (213 mil t), porque o Censo mostra só ~317 mil cariocas sem rede. O indicador certo provavelmente é "população sem tratamento adequado", não "sem rede".
- A parcela do potencial sob competência exclusivamente municipal cai de ~74% (mediana em A1) para ~32–44% nos arquétipos rurais (A4, A6, A7), puxada pelo esgoto de concessão estadual.

## Fontes de dados desta versão

- Censo 2022 (população, área, densidade, % urbana, esgoto, água, lixo) e PIB dos Municípios 2021: compilação pública das tabelas SIDRA 4714, 9923, 6805, 6803, 6892 e 5938 no repositório GitHub `nathan0werner/gs-mlam-saneamento-municipios`. 33 municípios não estão nessa compilação.
- Emprego industrial: Atlas do Desenvolvimento Humano 2010, via pacote R `abjData` (`pnud_muni`).
- Lista de municípios e coordenadas: repositório GitHub `kelvins/municipios-brasileiros`.
- Emissões setoriais para a checagem: SEEG 13, nota metodológica do setor Resíduos (2024: efluentes domésticos 25,2 Mt; disposição de resíduos sólidos 63,1 Mt).
- Potencial e MAC das medidas do Rio: Tabela 2 do Relatório Final MACC Rio 2030 (Centro Clima/COPPE/UFRJ, out/2026), escala base.
- Contorno dos estados (só para o mapa): `codeforamerica/click_that_hood` (brazil-states.geojson).

## Pendências para a versão da tese

1. Baixar as bases diretamente do SIDRA/IBGE e substituir a compilação do GitHub.
2. Incluir SEEG Municípios (emissões por setor), SENATRAN (frota), REGIC, MapBiomas e Siconfi.
3. Trocar o emprego industrial de 2010 por RAIS ou VAB industrial.
4. Conferir com as fichas do Anexo III a elegibilidade e a competência das medidas; avaliar usar o cenário Scale-Up em vez da escala base como referência.
5. Criar indicadores de escala para as 4 medidas sem base nacional (data centers, shore power, gás canalizado, assentamentos precários) e para o reflorestamento (área degradada do MapBiomas; a área territorial gerou valores absurdos e foi descartada).
6. Incorporar funções de escala e preços regionais (hoje a escala é linear e o MAC é igual ao do Rio).

## Versão 2 (dez/2026) — modelo integrado, provisório

O v1 acima continua onde estava. O v2 está em `03_modelagem/v2/` e `06_ferramenta/`; o relato completo, com decisões, tabelas e problemas, está em `03_modelagem/v2/RELATORIO_INTEGRACAO.md`. Nada do v2 é resultado da tese.

### O que mudou

- **Dados:** Censo 2022 e PIB 2021 direto do SIDRA (5.570 municípios), SEEG 14 Municípios (2025, GWP-AR5), frota SENATRAN (out/2026), REGIC 2018 e VAB industrial de 2021 no lugar do emprego industrial de 2010. Base em `03_modelagem/v2/base_municipal_v2.csv`.
- **Arquétipos:** mesmo método, com 19 variáveis (entram emissões per capita por setor, frota por habitante e REGIC) e teste de estabilidade por bootstrap. k = 8.
- **Transferência:** de "potencial do Rio × razão de população" para "abatimento unitário × estoque local × coeficiente calibrado no Rio", com duas referências (escala base e teto do Scale-Up) e teto pelas emissões do subsetor no SEEG do município.
- **Esgoto:** o estoque passou a ser a população em solução precária do Censo (fossa rudimentar, vala, rio ou mar), não mais a referência fixa de 1,5 milhão de habitantes.
- **MCDA:** ordem por MAC e por PROMETHEE II e SMAA para cada arquétipo, com o CAPEX das fichas no Monte Carlo.
- **Ferramenta:** `06_ferramenta/Modelo_MACC_sintetica_v2.xlsx` e `06_ferramenta/app_web_v2/` (abrir com `python -m http.server` dentro da pasta), com painel de priorização multicritério.
- **Validação:** `04_validacao/saidas/comparacao_v2*.csv` (base) e `comparacao_v2_teto*.csv`.

### Resultados

- 5.570 municípios em 8 arquétipos. Silhueta 0,17; estabilidade (ARI médio em 100 bootstraps) 0,896, percentil 5 de 0,733. Os índices preferem k = 4; k = 8 é o melhor dentro da faixa 7–12.
- **O A1 não se dividiu:** segue com 614 municípios e 127,6 milhões de habitantes. As variáveis novas reorganizaram os demais grupos e criaram um arquétipo de enclaves de energia e indústria pesada (A8, 129 municípios).
- 12 das 22 medidas têm indicador de estoque nacional (eram 17 no v1, cinco delas por proxy de população que foi abandonada). As outras dez só têm valor no Rio.
- Soma nacional: 30,4 MtCO₂e/ano na escala base (v1: 35,8) e 96,2 Mt no teto. Na base: resíduos 18,3 Mt, transportes 6,0, esgoto 5,0 (v1: 10,6), energia 1,0.
- O Rio reproduz as Tabelas 2 e 4 nas 22 medidas (desvio máximo de 0,014%).
- Checagem com o SEEG 14: esgoto equivale a 20% (base) e 27% (teto) dos efluentes domésticos; resíduos a 29% e 88% da disposição final; transportes a 3% e 13%.
- Teto do SEEG: 24 municípios limitados na base e 2.769 no teto.
- Controles: o erro do esgoto em Fortaleza cai de +226% para −9% e Serra Talhada deixa de reprovar em efluentes. Em resíduos nada muda (Serra Talhada segue com razão 1,05). O total continua 89% abaixo do plano de Fortaleza na base e 60% no teto.
- MCDA ilustrativo: o esgotamento fica em 1º com pesos iguais nos oito arquétipos; τ entre MAC e PROMETHEE entre −0,33 e 0,21.

### Limitações

- Estoques são proxies: frota registrada, população urbana, resíduo per capita do Rio aplicado a todos.
- O teto de resíduos (55 Mt) excede as emissões dos inventários locais em todos os controles e não deve ser lido como potencial.
- A elegibilidade por arquétipo é a do v1, herdada pelo arquétipo predominante; o MAC é o do Rio.
- Em 27 municípios o SEEG traz disposição final de resíduos menor ou igual a zero; neles não há teto municipal.
- Sobreposições entre medidas só têm um desconto aproximado, no teto.
- Pesos, notas C3–C6, limiares e distribuições do MCDA não foram elicitados.

### Pendências

1. Decidir o valor do esgoto no Rio: 213.305 t (Tabela 2) ou 24.531 t (estoque do Censo). Os dois estão em `03_modelagem/v2/saidas/esgoto_rio_dois_valores.csv`.
2. Indicadores para as dez medidas pendentes; a primeira é o Morar Carioca (domicílios em favelas, SIDRA 9883/9884/9890).
3. Resíduo per capita por município (SNIS/SINISA) e fator por tipo de destino.
4. Dividir o A1 (segunda clusterização interna ou outro desenho).
5. Conferir a elegibilidade e a competência com as fichas do Anexo III.
6. Preços regionais e funções de escala.
7. Controles fora do A1 com potencial quantificado e um controle com MACC própria.
8. Atualizar `02_metodos/Metodos_do_estudo.xlsx` (não foi regerada no v2; variáveis, arquétipos e regras atuais estão nos CSV de `03_modelagem/v2/`).
9. Correção ao texto do v1: os municípios sem dados eram 32 do Censo mais Boa Esperança do Norte/MT, criado depois do Censo.


## Versão 2.1 — correções após a verificação independente (dez/2026)

A verificação (`00_coordenacao/VERIFICACAO.md`) apontou defeitos no v2. Foram corrigidos no modelo, na planilha e na aplicação web:

1. **Esgoto no Rio (decisão do autor):** o Rio passa a usar a regra geral, com o estoque do Censo 2022. O modelo dá 24.531 t/ano na base e 35.350 t no teto, e não os 213.305 t da Tabela 2, cuja quantidade (1,5 milhão de habitantes) não tem lastro no Censo. A Ficha 14 do relatório do Rio deve ser revista. Com isso, o critério de aceite 1 vale para 21 das 22 medidas.
2. **Porte mínimo:** BRT, e-BRT, VLT e VLP só são elegíveis acima de 500 mil habitantes; BRS, hubs de caminhões elétricos e bicicletas compartilhadas, acima de 100 mil. Limiares provisórios, em `03_modelagem/v2/regras_v2.py`.
3. **Teto nunca abaixo da base:** no Scale-Up, o modelo parte da escala base e distribui a folga do subsetor em proporção ao acréscimo de cada medida.
4. **Teto substituto:** onde o SEEG municipal não traz emissão positiva (27 municípios em disposição final, 45 em transportes), o teto é a mediana per capita do arquétipo × população. Provisório.
5. **Rotulagem:** colunas `status` e `fonte` acrescentadas aos resumos que não as tinham.

Resultados do v2.1: total nacional de 29,8 Mt/ano na escala base e 94,5 Mt no teto (92,1 Mt descontando sobreposições). Por setor (base / teto): resíduos 18,3 / 55,0; transportes 5,7 / 28,7; esgoto 4,8 / 6,7; energia 1,0 / 3,8. Excel × Python: idênticos em 7 municípios; JavaScript × Python: desvio máximo de 0,007% em 5.570 × 22 × 2 valores. Planilha com 28.481 fórmulas e zero erros.

Correções de números do relatório de integração: a estabilidade para k = 8 é 0,896 (percentil 5 de 0,733), e não 0,90 (0,81); são 11 medidas calculáveis por coeficiente calibrado no Rio, 10 pendentes e o esgoto à parte.

Não corrigido: A1 continua sem se dividir; reflorestamento, data centers e demais medidas pendentes seguem sem indicador; a planilha `02_metodos/Metodos_do_estudo.xlsx` ainda descreve o v1.
