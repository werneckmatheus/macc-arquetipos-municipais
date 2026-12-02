# Relatório do agente TRANSFERÊNCIA — de "escala por população" para "abatimento unitário × estoque local"

Data: 01/12/2026. Arquivos desta entrega, todos em `03_modelagem/v2/`:

- `medidas_unitarias.csv`: 22 medidas, colunas do contrato e colunas extras de parâmetros.
- `gerar_medidas_unitarias.py`: gera o CSV e refaz as conferências (rodar com `python3 gerar_medidas_unitarias.py`).
- `RELATORIO_TRANSFERENCIA.md`: este arquivo.

Fonte única dos números: Relatório Final "Curvas MACC Rio 2030 – Visão Integrada" (Centro Clima/COPPE/UFRJ, 26/10/2026): Tabela 2, Tabela 4, Seções 3.1, 5.1 e 5.1.2, Anexo II (Tabela A.II.1) e as 22 fichas do Anexo III. Nenhum valor foi estimado por mim, exceto onde está escrito "derivação minha" ou "de memória, confirmar".

## 1. Resultado em uma página

- **Abatimento unitário:** extraído para as 22 medidas. Em 21 delas refiz o abatimento a partir dos parâmetros físicos da ficha (km/ano, consumo, fatores de emissão) e o resultado fecha com a Tabela 2 com desvio máximo de 0,04%. A exceção é o Refloresta Rio (id 22): a ficha traz só o total de 12.403 tCO₂e/ano como premissa, então o unitário é a divisão simples.
- **Scale-Up:** abatimento unitário × quantidade do teto reproduz a Tabela 4 nas 22 medidas (diferenças de até 3 t por arredondamento do multiplicador).
- **Indicador de estoque local:** 2 medidas têm indicador derivável das bases do contrato (resíduos e esgoto, ambos com ressalvas), 10 têm proxy provisória e 10 ficam pendentes de fonte externa.
- **Esgoto:** o problema é maior que a escolha entre "sem rede" e "sem tratamento". A quantidade do projeto do Rio não tem lastro no Censo, e o fator unitário da ficha só vale para soluções precárias (ver seção 4).

## 2. Como usar o CSV no modelo v2

Para o município *i* e a medida *m*:

```
qtd(i,m)       = min( estoque(i,m) × coef(m) ,  teto físico(i,m) )
potencial(i,m) = abatimento_unitario(m) × qtd(i,m) × elegibilidade(arquétipo, m)
```

- `abatimento_unitario_t_por_unidade` está em tCO₂e por unidade física por ano.
- `coef_base_por_unidade_de_estoque` e `coef_teto_por_unidade_de_estoque` convertem o indicador municipal em quantidade de unidades físicas, na ambição da escala base e no teto do Scale-Up. São calibrados no Rio. Onde aparecem como texto ("1.000 ÷ onibus_Rio"), o denominador é o valor do Rio (3304557) em `frota_municipios.csv`, que ainda não existia quando rodei.
- Por construção, o Rio reproduz a Tabela 2 (coef base) e a Tabela 4 (coef teto) em toda medida com indicador. Nas medidas pendentes, o integrador pode fixar para o Rio a quantidade do relatório e zero para os demais, até haver fonte.
- `capex_unitario` é o CAPEX da tecnologia do projeto por unidade física; `capex_incremental_unitario` desconta o CAPEX da linha de base quando a ficha o informa. As bases monetárias variam (2025 na maioria; ver `capex_unidade_e_base`).
- O MAC continua igual ao do Rio. A regionalização de preços não foi tratada aqui.

Regras de não somar (Seção 5.1.2 do relatório), que valem também fora do Rio:

| Par | Regra |
|---|---|
| BRT Euro VI (1) × e-BRT (2) | No teto, contar só a eletrificação |
| Eletropostos (7) × táxis (6) | O eletroposto não gera abatimento adicional se atende frota já contada |
| Morar Carioca (21) × esgoto (20) | Onde houver a medida 20, somar do Morar Carioca só o vetor elétrico (0,0124 t/domicílio·ano) |
| Biometanização (19) × Lixo Zero (18) | No teto de 100% do RSU, os orgânicos da coleta pública já estão no Lixo Zero |

## 3. Tabela-resumo das 22 medidas

| id | Medida | Unidade | Base Rio | Teto Rio | t/unidade·ano | Fecha Tabela 2 | Indicador local |
|---|---|---|---|---|---|---|---|
| 1 | BRT Euro VI | articulado | 300 | 300 | 74,16 | sim | pendente |
| 2 | Eletrificação BRT | articulado elétrico | 102 | 488 | 135,63 | sim | pendente |
| 3 | BRS | km de faixa | 100 | 172,8 | 145,69 | sim | `onibus` (proxy) |
| 4 | Eletrificação SPPO | ônibus | 1.000 | 3.966 | 75,70 | sim | `onibus` (proxy) |
| 5 | Ônibus escolar | ônibus escolar | 54 | 270 | 44,98 | sim | pendente |
| 6 | Táxis elétricos | táxi | 5.000 | 34.506 | 13,07 | sim | pop. urbana (proxy) |
| 7 | Eletropostos | ponto DC 50 kW | 100 | 897 | 76,45 | sim | `automoveis` (proxy) |
| 8 | VUCs elétricos | VUC | 800 | 6.000 | 12,18 | sim | `caminhoes` (proxy) |
| 9 | VLT | km | 27,8 | 27,8 | 259,89 | sim | pendente |
| 10 | VLP | km de corredor | 60,42 | 60,42 | 34,48 | sim | pendente |
| 11 | Ciclovias | km | 1.069 | 1.069 | 2,863 | sim | pop. urbana (proxy) |
| 12 | Bicicletas compartilhadas | bicicleta | 4.485 | 4.485 | 0,1643 | sim | pop. urbana (proxy) |
| 13 | Solar FV | MWp | 414 | 1.656 | 66,03 | sim | `populacao` (proxy) |
| 14 | IP LED | luminária | 65.000 | 80.000 | 0,04003 | sim | pop. urbana (proxy) |
| 15 | Backup GN data center | MW | 3.200 | 3.200 | 1,543 | sim | pendente |
| 16 | Shore power | escala de cruzeiro | 84 | 121 | 118,42 | sim | pendente |
| 17 | Purga Zero | Nm³/ano | 2.000.000 | 6.665.716 | 0,02068 | sim | pendente |
| 18 | Lixo Zero UTM + WTE | t RSU/ano | 1.095.000 | 3.285.000 | 0,549 | sim | RSU coletado (derivado) |
| 19 | Biometanização | t orgânico/ano | 9.000 | 116.162 | 1,089 | sim | RSU coletado (proxy) |
| 20 | Esgotamento | habitante | 1.500.000 | 2.161.506 | 0,1422 | sim | pop. sem rede (derivado; ver seção 4) |
| 21 | Morar Carioca | domicílio | 50.000 | 519.030 | 0,4503 | sim | pendente (fonte nacional existe) |
| 22 | Refloresta Rio | ha efetivo | 1.200 | 8.000 | 10,34 | só por divisão | pendente |

"Fecha" significa: abatimento refeito com os parâmetros da ficha dentro de 1% da Tabela 2. Nas medidas 4 e 5 a linha de base (tCO₂e da frota a diesel) vem pronta do "Estudo PCRJ", sem consumo por km, então a conferência cobre só a aritmética da ficha.

## 4. Esgotamento sanitário: qual é o indicador correto

**O que a ficha faz.** O fator de 0,1422 tCO₂e/hab·ano é a diferença entre uma linha de base de soluções precárias (MCF ponderado de 0,6289: fossa rudimentar, vala, rio/mar; 0,2133 t/hab·ano) e uma ETE UASB com queima de biogás (0,0711 t/hab·ano). A quantidade de 1,5 milhão de habitantes é uma meta ("atingir 90%" do Marco Legal), não uma contagem.

**O que não fecha.**

1. A ficha e o Anexo II atribuem ao Censo 2022 do Rio 22,9% da população em fossa rudimentar, vala ou rio/mar (19,4% + 2% + 1,5%) e mais 11,9% em fossa séptica, total de 34,8% (2.161.506 hab). Na base do estudo, compilada do Censo 2022, o Rio tem 94,9% dos moradores com rede (`pct_esgoto_rede`), ou seja, 5,1% sem rede (~317 mil hab). A média nacional ponderada da mesma base é 36,9% sem rede.
2. Os percentuais 19,4%, 2,0% e 1,5% coincidem com a distribuição do Brasil inteiro no Censo 2022, pelo que lembro (de memória, confirmar na tabela de tipo de esgotamento do SIDRA). A hipótese mais provável é que a ficha aplicou a distribuição nacional à população do Rio.
3. O texto da Seção 3.1.4 descreve os 1,5 milhão como "moradores hoje atendidos por fossas rudimentares ou lançamento in natura". Pelo Censo, esse grupo no Rio é no máximo ~317 mil.

**Por que "população sem tratamento adequado" também não resolve sozinha.** O Censo mede para onde vai o esgoto do domicílio (rede, fossa, vala), não se a rede leva a uma ETE. O déficit real do Rio é de tratamento de esgoto já coletado. Mas o fator de 0,1422 não se aplica a essa população, porque a linha de base muda: esgoto coletado e lançado em rio emite muito menos metano que fossa rudimentar. Com os próprios parâmetros da ficha (54 gDBO e 16 gN por hab·dia, Bo 0,6, projeto UASB a 0,0711 t/hab·ano) e os fatores-padrão do IPCC 2019 para lançamento em corpos d'água (de memória, confirmar: MCF 0,11 e EF N₂O 0,005 em rios; MCF 0,19 e EF N₂O 0,019 em corpos hipóxicos ou eutrofizados), a derivação minha, provisória, dá:

| Linha de base da população | t/hab·ano na base | Abatimento com UASB (t/hab·ano) |
|---|---|---|
| Soluções precárias (ficha; MCF 0,6289) | 0,2133 | 0,1422 |
| Fossa séptica (MCF 0,5; sem N₂O na base) | ~0,160 | ~0,089 |
| Rede sem tratamento, corpo hipóxico | ~0,108 | ~0,037 |
| Rede sem tratamento, rio (padrão) | ~0,048 | ~−0,024 (o projeto emite mais) |

O sinal negativo da última linha vem do N₂O da ETE (EF 0,016) e do metano residual do UASB. Isso indica que tratar esgoto já coletado tem ganho climático pequeno ou nulo com essa tecnologia e esses fatores. O ganho está em tirar gente de fossa rudimentar e vala.

**Proposta de indicador.**

- Indicador correto para o fator da ficha: população em domicílios com fossa rudimentar ou buraco, vala, rio/lago/mar, outra forma ou sem banheiro (Censo 2022, por município). Essa abertura não está nas bases atuais; pedir ao agente DADOS em `censo_pib_oficial.csv`.
- Provisório com as bases do contrato: `populacao × (1 − pct_esgoto_rede/100)`. Inclui fossa séptica e por isso é limite superior. Soma nacional: 74,8 milhões hab × 0,1422 = 10,6 MtCO₂e/ano, 42% dos 25,2 Mt de efluentes domésticos do SEEG, dentro do critério de aceite 2.
- Segundo estrato, opcional: população com rede e sem tratamento (SNIS/SINISA ou Atlas Esgotos da ANA), com fator próprio a derivar por tipo de corpo receptor. Enquanto esse fator não for validado, não incluir.
- A coluna `esgoto_adequado` da base é binária (0/1) e não serve como estoque.

**Consequência para o critério de aceite 1.** Com o indicador do Censo, o Rio dá ~45 mil tCO₂e/ano (317 mil × 0,1422), contra 213.305 da Tabela 2. O fator unitário fecha; a quantidade não. Recomendo que o integrador trate a medida 20 no Rio como exceção documentada: reproduz a Tabela 2 usando a quantidade do relatório (1,5 milhão) e mostra ao lado o valor limitado pelo estoque do Censo. A decisão de qual valor vale para a tese é do autor, porque implica rever a Ficha 14.

## 5. Indicador de estoque local por medida

Colunas citadas: `frota_municipios.csv` (automoveis, onibus, micro_onibus, caminhoes), `seeg_municipios.csv` (emis_transportes, emis_residuos, emis_energia) e `base_municipal_preliminar.csv` (populacao, pct_pop_urbana, pct_esgoto_rede, pct_lixo_coletado, densidade_hab_km2).

**Derivados das bases (2)**

- **18 Lixo Zero:** RSU coletado = `populacao × pct_lixo_coletado/100 × geração per capita × 365`. No Rio, 9.000 t/dia para 6,158 milhões com coleta dá 1,46 kg/hab·dia, valor alto porque inclui lixo público e remoção gratuita (só o domiciliar é 0,83 kg/hab·dia). Para os demais municípios é preciso per capita próprio (SNIS/SINISA por município ou faixa de porte). Referência nacional de ~1,04 kg/hab·dia (Panorama ABREMA, de memória, confirmar). Com ela, a soma nacional seria ~70 Mt de RSU × 0,549 = ~38 MtCO₂e/ano, abaixo dos 63,1 Mt do SEEG. Duas ressalvas: o fator supõe aterro sanitário com 50% de captura (lixão tem outra linha de base) e usa compromisso de metano, que não é comparável ano a ano com o inventário.
- **20 Esgoto:** ver seção 4.

**Proxies provisórias (10)**

- **4 SPPO:** `onibus` × fração de ônibus urbanos municipais, calibrada no Rio (3.966 ÷ ônibus do Rio na SENATRAN). A SENATRAN conta fretamento, rodoviário e turismo; a fração varia entre cidades.
- **3 BRS:** `onibus`, mesma lógica (km de faixa por ônibus). Proxy fraca; o abatimento depende de passageiros no corredor.
- **8 VUCs:** `caminhoes`. O ideal é caminhão leve/VUC por PBT, que a base não separa.
- **7 Eletropostos:** `automoveis`. A regra física do relatório é 1,3 kW público por veículo elétrico; falta a frota elétrica esperada em 2030.
- **6 Táxis:** população urbana. O teto de 1 táxi por 180 habitantes é lei municipal do Rio. Onde não há GNV, a linha de base é gasolina ou etanol e o unitário muda.
- **11 Ciclovias e 12 bicicletas compartilhadas:** população urbana, com `densidade_hab_km2` como filtro de elegibilidade.
- **13 Solar:** `populacao` como proxy do consumo elétrico do poder público municipal (382 kWh/hab·ano no Rio). Usar 0,0461 t/MWh × produtividade FV local em vez de t/MWp fixo.
- **14 IP LED:** população urbana × 0,0865 ponto/hab (537 mil pontos no Rio) × fração ainda não convertida. A fração local não tem fonte; no Rio é 14,9%.
- **19 Biometanização:** RSU coletado × fração de orgânicos de grandes geradores (teto do Rio = 3,54% do RSU).

**Pendentes (10)**

| id | Medida | O que falta | Fonte possível |
|---|---|---|---|
| 1, 2 | BRT Euro VI e e-BRT | frota de articulados em BRT | BRTData, NTU/ANTP, contratos locais |
| 5 | Ônibus escolar | frota escolar municipal | INEP (Censo Escolar), FNDE (PNATE, Caminho da Escola) |
| 9, 10 | VLT e VLP | km de projeto no município | PlanMob, Novo PAC |
| 15 | Data centers | MW de backup | MME/ONS |
| 16 | Shore power | escalas de cruzeiro por porto | ANTAQ, CLIA Brasil |
| 17 | Purga Zero | extensão da rede de gás | concessionárias, ABEGÁS |
| 21 | Morar Carioca | domicílios em favelas | Censo 2022, SIDRA 9883/9884/9890 (fonte nacional pronta) |
| 22 | Reflorestamento | área restaurável e fator por bioma | MapBiomas, passivo do Código Florestal |

A medida 21 é a pendência mais barata de resolver: a fonte é nacional, municipal e pública.

**Tetos de cima para baixo com o SEEG.** Independentemente do indicador, limitar a soma das medidas 1–12 a uma fração de `emis_transportes` do município, e as medidas 18–19 a `emis_residuos`. Isso protege o critério de aceite 2 contra proxies ruins.

## 6. Inconsistências encontradas no relatório

Ordenadas pelo efeito sobre o modelo v2.

1. **Esgoto, população-alvo (Ficha 14, Anexo II linha 13, Seção 3.1.4).** 34,8% dos cariocas fora da rede, atribuídos ao Censo 2022, contra 5,1% na base do estudo. Detalhe na seção 4. Afeta 213 mil t na base e 307 mil t no Scale-Up, e também o desconto de sobreposição com o Morar Carioca.
2. **Esgoto e Morar Carioca usam parâmetros diferentes para o mesmo fenômeno.** Ficha 14: 54 gDBO/hab·dia, MCF 0,6289, EF N₂O da base 0,005, projeto UASB. Ficha 18: 120 gDBO/domicílio·dia (~45 g/hab), MCF 0,634, EF N₂O da base 0,019, projeto lodo ativado (0,018 kgCH₄/kgDBO). Por isso 0,14 e 0,17 t/hab·ano.
3. **Resíduos: captura de biogás no mesmo aterro.** Ficha 10 (biometanização) usa 0% e Ficha 13 (Lixo Zero) usa 50%. O relatório reconhece; harmonizado, o unitário da biometanização cai de 1,089 para ~0,54 t/t.
4. **Biometanização, teto circular.** As 116.162 t/ano do Scale-Up são calculadas a partir de uma meta de emissões do PDS (126.500 t) dividida pelo fator da ficha, não de um estoque de resíduos.
5. **Lixo Zero, método.** Compromisso de metano em vez de decaimento de primeira ordem (nota da própria ficha). O abatimento de 2030 fica superestimado em relação ao inventário.
6. **BRS, demanda.** Os 3.645.150 PKT/dia são a média por corredor de quatro corredores de 2013 (1.279.000 pax/dia × 11,4 km ÷ 4), atribuída a 100 km de faixa. O abatimento por km não tem relação física com a extensão, e o Scale-Up multiplica por km. A ocupação média de 80 passageiros é a capacidade do veículo.
7. **SPPO, frota e dias.** Quatro números de frota (3.405, 3.687, 3.966 e ~4.000) e três percentuais para os 1.000 ônibus (~20%, ~25% e 27%). Linha de base com 252 dias e projeto com 72.000 km/ano; a ficha reconhece.
8. **Purga Zero, teto.** 100% das emissões fugitivas do inventário, que incluem vazamentos que a tecnologia não trata, e mistura de GWP (AR5 no teto, AR6 na ficha). O Anexo II reconhece.
9. **Laneshift e Eletroposto, tetos.** A ficha do Laneshift dimensiona a infraestrutura pela energia da frota, "não por um número fixo de hubs", mas o Scale-Up multiplica por hubs (15 ÷ 2). A mesma meta de 15 eletropostos até 2028 aparece na ficha do Eletroposto como referência.
10. **Refloresta, área plantada.** Ficha 15 e Seção 3.1.4: 1.320 ha plantados. Anexo II linha 14, no título: "1.500 ha plantados = 300.000 mudas/ano". O texto da mesma linha fala em ~0,53 milhão de mudas/ano. A remoção de 10,34 t/ha·ano não tem memória de cálculo.
11. **Fator de emissão do táxi a GNV.** 181,09 g/km na Ficha 07 e 217 g/km na Ficha 02 (ciclovias).
12. **VLP, demanda.** ~17.260 pax/dia adotados contra 6.000 observados no corredor de referência (nota da própria ficha).
13. **Ônibus escolar.** CAPEX por veículo elétrico (R$ 4,10 mi) maior que o do ônibus urbano do SPPO (R$ 3,91 mi), sem explicação; emissão de base sem memória.
14. **Solário, teto.** 2.371.893 MWh/ano para edificações públicas municipais equivale a 382 kWh por habitante por ano. Parece alto para prédios municipais; conferir na p. 272 do PDS se inclui outros consumos públicos.
15. **Menores.** IP: 457 mil luminárias no texto e 467.900 no cálculo do CAPEX. Eletroposto: OPEX de R$ 7.014 numa linha e R$ 7.826 no total. Shore power: custo do Scale-Up (R$ 948.441) é a base mais R$ 290.000 exatos, não base × 1,4405. BikeRIO: o lote de 4.485 excede o saldo até a meta em ~1.185 bicicletas (Anexo II reconhece). FE de 42,77 g/PKT só fecha normalizando ônibus (60%) e automóvel (32%) para 92%.

## 7. Limites desta entrega

- `frota_municipios.csv` e `seeg_municipios.csv` ainda não existiam. Os coeficientes que dependem do valor do Rio nessas bases estão como fórmula, e não testei nenhuma proxy de frota.
- Não consultei fontes externas. Os dois valores citados de memória (distribuição nacional do esgotamento no Censo 2022; per capita de RSU da ABREMA) e os fatores do IPCC da seção 4 precisam de conferência antes de entrar na tese.
- As elegibilidades por arquétipo da lista MED não foram revistas.
