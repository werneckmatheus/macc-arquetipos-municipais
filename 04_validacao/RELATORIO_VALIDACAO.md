# Relatório de validação externa (H2) — rodada com o modelo v1

Agente VALIDACAO, 1 dez. 2026. Modelo comparado: `03_modelagem/saidas/macc_sintetica_municipios_preliminar.csv` (v1, escala linear a partir do Rio).

## Resumo

- Três controles com inventário e plano: **Fortaleza (A1)**, **Recife (A1)** e **Serra Talhada (A3)**. Três reservas só com inventário: São Paulo (A1), Curitiba (A1) e Extrema (A2, só o total).
- O v1 **subestima muito** o potencial frente aos planos: erro relativo do total de −85% em Fortaleza (plano 2030) e −92% no Recife (plano 2050). A exceção é o esgoto em Fortaleza, superestimado em +226%.
- A ordenação das medidas quase não coincide com a dos planos: τ de Kendall de 0,22 (Fortaleza, 9 pares) e 0,20 (Recife, 6 pares).
- O teste "potencial < emissões" **falha em Serra Talhada**: resíduos sólidos (razão 1,05) e efluentes (1,10). Em São Paulo, resíduos fica no limite (0,98).
- Isto ainda não é uma validação. Os planos medem outra coisa (redução frente a um cenário tendencial, com medidas federais e metas de neutralidade) e a correspondência entre ações e medidas é provisória.

## 1. Municípios escolhidos

| Município | Código IBGE | Arquétipo | Papel | Inventário | Potenciais no plano |
|---|---|---|---|---|---|
| Fortaleza (CE) | 2304400 | A1 | controle | 2014, 2018 (referência) e 2020, GPC BASIC | por ação, 2030/2040/2050 (21 ações) |
| Recife (PE) | 2611606 | A1 | controle | 2017, GPC BASIC | por meta, só 2050 (9 metas) |
| Serra Talhada (PE) | 2613909 | A3 | controle | 2019, GPC | só uma ação em tCO₂e (iluminação LED) |
| São Paulo (SP) | 3550308 | A1 | reserva | 2023, GPC BASIC | não obtido |
| Curitiba (PR) | 4106902 | A1 | reserva | 2019 e 2020, GPC BASIC | não obtido |
| Extrema (MG) | 3125101 | A2 | reserva | 2014, só o total | não há |

Por que estes:

- **Fortaleza** é o único caso encontrado com tabela de contribuição de cada ação em tCO₂e (Tabela 3 do plano), o que permite erro por setor e τ por medida.
- **Recife** tem inventário com resíduos sólidos e efluentes separados e reduções por meta, embora só para 2050.
- **Serra Talhada** é o único município fora de A1 com inventário setorial e plano publicados que encontrei (92 mil habitantes, A3). O plano quase não quantifica reduções.

**Limitação de arquétipo.** Todas as capitais estão em A1, então os dois controles com potenciais quantificados são A1. Fora de A1 há um controle (A3) com inventário e uma reserva (A2) só com o total. Os arquétipos A4 a A7 não têm controle nenhum. Fortaleza e Recife também têm planos da mesma família metodológica (ICLEI, mesmos eixos e cenários), o que reduz a independência entre os dois.

## 2. Dados encontrados

Tudo está em `controles.csv` (117 linhas), com ano, unidade (tCO₂e/ano), GWP, nível GPC, fonte e observação por linha. As colunas do contrato vêm primeiro; as demais são extras. A coluna `referencia` marca o inventário usado como referência quando há mais de um ano.

### Inventários (tCO₂e)

| Município | Ano | GWP | Transportes | Energia estacionária | Resíduos sólidos | Efluentes | Total | Fonte |
|---|---|---|---|---|---|---|---|---|
| Fortaleza | 2014 | n/i | 2.588.550 | 841.818 | 1.642.192 | 58.594 | 5.139.514 | [Plano de Ação Climática](https://americadosul.iclei.org/wp-content/uploads/sites/19/2021/06/20-fortaleza-acaoclimat-digital-copy-1.pdf) |
| Fortaleza | 2018 | AR5 | 2.064.569 | 807.866 | 702.865 | 518.401 | 4.093.718 | [4º inventário](https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/4_Inventario_de_Emissoes_de_GEE_2018_R-C40_1.pdf) |
| Fortaleza | 2020 | AR5 | 1.613.674 | 675.062 | 824.623 | 526.906 | 3.639.660 | [5º inventário](https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/5_Inventario_de_Emissoes_de_GEE_2020_R-C40_1.pdf) |
| Recife | 2017 | AR4 | 1.738.933 | 625.569 | 407.266 | 271.840 | 3.043.608 | [Inventário 2017](https://americadosul.iclei.org/wp-content/uploads/sites/19/2020/12/10-recife-inventarioogee-iclei.pdf) |
| Serra Talhada | 2019 | n/i | 56.010,08 | 30.292,46 | 6.807,01 | 2.772,67 (provisório) | 95.882,22 | [Plano Local de Ação Climática](https://serratalhada.pe.gov.br/site/wp-content/uploads/2023/08/Plano-Local-de-Acao-Climatica-de-Serra-Talhada-SITE-1.pdf) |
| São Paulo | 2023 | AR5 | 7.262.733 | 2.761.652 | 1.238.646 (resíduos, total) | — | 11.263.031 | [Síntese do inventário 2023](https://prefeitura.sp.gov.br/documents/d/meio_ambiente/sintese-do-inventario-gpc-2023-final-em-2026-07-07-1-pdf) |
| Curitiba | 2019 | AR5 | 2.124.954 | 905.579 | 400.204 (resíduos, total) | — | 3.430.736 | [Inventário 2017–2020](https://mid.curitiba.pr.gov.br/2025/00461419.pdf) |
| Curitiba | 2020 | AR5 | 1.904.888 | 899.752 | 359.951 (resíduos, total) | — | 3.164.591 | idem |
| Extrema | 2014 | n/i | — | — | — | — | 131.931,01 | [Programa Extrema no Clima](https://www.extrema.mg.gov.br/wp-content/uploads/2023/03/Programa_Extrema-_no_Clima_v2.pdf) |

n/i = não informado na fonte.

Ressalvas sobre esses números:

- **Fortaleza 2014, transportes.** A Tabela 2 do plano traz 2.588.910 e o Anexo III traz 2.588.550. Adotei o do Anexo III, que fecha com o total.
- **Fortaleza, efluentes.** O valor salta de 58.594 (2014) para 518.401 (2018). É mudança de método entre inventários, não de emissão.
- **Recife.** Usei o total de cada setor. A coluna BASIC do inventário traz transportes de 1.074.300 e total de 2.371.348. O gráfico do plano troca os rótulos de energia e transporte; vale o inventário.
- **Serra Talhada, efluentes.** A Tabela 4 rotula a linha de 2.772,67 como "Coleta". Atribuí a efluentes porque equivale a 29% do setor, a fatia de efluentes domésticos no Gráfico 5. Está como provisório e precisa ser conferido no PDF. As tabelas setoriais do mesmo plano somam valores um pouco diferentes da tabela-resumo (energia 27.887,78; transporte 55.507,39).
- **Resíduos sólidos de Serra Talhada** = aterramento (6.135,69) + incineração (671,32).

### Potenciais dos planos

**Fortaleza**, Tabela 3 do plano, cenário ambicioso, em mil tCO₂e ([fonte](https://americadosul.iclei.org/wp-content/uploads/sites/19/2021/06/20-fortaleza-acaoclimat-digital-copy-1.pdf)):

| Ação | Setor | 2030 | 2040 | 2050 |
|---|---|---|---|---|
| A – Eletricidade 100% renovável | Energia | 224 | 615 | 670 |
| B – Meta de eficiência energética | Energia | 72 | 117 | 346 |
| C – Neutralizar emissões dos combustíveis fósseis | Energia | 121 | 282 | 552 |
| D – Evolução tecnológica, equipamentos elétricos | Energia | 63 | 122 | 233 |
| E – Biodiesel no diesel, estacionária | Energia | 2 | 3 | 3 |
| F – Aproveitamento/queima de CH₄, resíduos sólidos | Resíduos | 805 | 1.673 | 1.626 |
| G – Evitar resíduos em aterro | Resíduos | 82 | 161 | 189 |
| H – Aproveitamento/queima de CH₄, ETEs | Efluentes | 30 | 212 | 420 |
| I – Compensação, efluentes | Efluentes | 130 | 155 | 46 |
| J – Compensação, resíduos | Resíduos | 274 | – | – |
| K – BRT | Transportes | 38 | 40 | 44 |
| L – Faixas exclusivas de ônibus | Transportes | 287 | 301 | 331 |
| M – Expansão do metrô | Transportes | 14 | 18 | 22 |
| N – Rede cicloviária | Transportes | 5 | 16 | 27 |
| O – Frota elétrica e híbrida | Transportes | 59 | 153 | 217 |
| P – Eletricidade renovável, transportes | Transportes | 4 | 22 | 31 |
| Q – Biodiesel no diesel, transporte | Transportes | 61 | 80 | 105 |
| R – Eficiência energética, mobilidade urbana | Transportes | 108 | 230 | 385 |
| S – Eficiência energética, aeroviário | Transportes | 128 | 295 | 563 |
| T – Compensação, mobilidade urbana | Transportes | 611 | 1.379 | 2.675 |
| U – Compensação, aeroviário | Transportes | 236 | 561 | 1.092 |
| **Total** | | **3.354** | **6.434** | **9.577** |

As ações de compensação (I, J, T, U) ficaram fora do "potencial de redução" na comparação e aparecem em coluna separada.

**Recife**, reduções por meta até 2050, "em relação ao total emitido pelo setor em 2017" ([fonte](https://americadosul.iclei.org/wp-content/uploads/sites/19/2020/12/plac-recife-digital-v5.pdf)):

| Eixo e meta | Redução (tCO₂e) |
|---|---|
| Energia 1 – eletricidade 100% renovável até 2037 | 650 mil |
| Energia 2 – neutralizar combustíveis fósseis estacionários | 512 mil |
| Energia 3 – reduzir o consumo em 20% frente ao tendencial | 145,7 mil |
| Saneamento 1 – reduzir a disposição em aterro em até 50% | 141 mil |
| Saneamento 2 – tratamento de resíduos sem emissões | 434,9 mil |
| Saneamento 3 – tratamento de efluentes sem emissões | 289 mil |
| Mobilidade 1 – transporte individual em no máximo 20% | 203 mil |
| Mobilidade 2 – frota de transporte público 100% elétrica | 115 mil |
| Mobilidade 3 – compensar emissões residuais | 2,408 milhões (compensação) |

**Serra Talhada**: só a modernização da iluminação pública tem valor, 156,23 tCO₂e/ano (ação já realizada). As demais metas estão em percentual: reduzir 25% das emissões até 2030 frente a 2019, 20% menos resíduos em aterro, 20% de esgoto tratado, 50% de reaproveitamento do metano.

### O que não foi encontrado

- **Belo Horizonte**: a página do PREGEE cita cenários de −37% (2030) e −41% (2040) mas não traz valores em tCO₂e; os dados do inventário estão num painel Power BI, sem texto.
- **Salvador**: o sumário do inventário existe, mas o site não pôde ser acessado desta sessão.
- **São Paulo e Curitiba**: inventários obtidos; os potenciais por ação do PlanClima SP e do PlanClima Curitiba não foram localizados em texto legível.
- **Extrema**: emissões por setor não constam no documento.
- **SEEG Municípios**: não usado aqui. O arquivo `01_dados/processados/seeg_municipios.csv` ainda não existia quando esta rodada foi feita.

## 3. Resultados da comparação com o v1

Arquivos: `saidas/comparacao_v1.csv` (município × setor × ano de inventário) e `saidas/comparacao_v1_pares.csv` (ação do plano × medidas do modelo). Para reproduzir: `python validacao.py`.

### 3.1 Potencial sintético frente às emissões do inventário (deve ser < 1)

| Município (ano) | Transportes | Energia estacionária | Resíduos sólidos | Efluentes | Total |
|---|---|---|---|---|---|
| Fortaleza (2018) | 0,043 | 0,014 | 0,342 | 0,188 | 0,107 |
| Recife (2017) | 0,031 | 0,011 | 0,357 | 0,254 | 0,090 |
| Serra Talhada (2019) | 0,044 | 0,014 | **1,052** | **1,096** | 0,137 |
| São Paulo (2023) | 0,057 | 0,020 | 0,977 (resíduos + efluentes) | — | 0,149 |
| Curitiba (2019) | 0,030 | 0,009 | 0,457 (resíduos + efluentes) | — | 0,074 |
| Extrema (2014) | — | — | — | — | 0,067 |

- **Serra Talhada reprova o teste** em resíduos e efluentes: o modelo abate mais do que o município emite. A escala por população leva para um município de 92 mil habitantes o fator de emissão per capita do Rio. A ressalva é que o valor de efluentes é provisório e o inventário não informa o GWP.
- **São Paulo fica no limite** em resíduos (0,98), o que também é implausível: o Lixo Zero sozinho abateria 90% das emissões do setor.
- Em transportes e energia o potencial é de 1% a 6% das emissões em todos os casos. O teste passa, mas pela razão oposta: o modelo cobre pouco desses setores.
- Com o inventário de 2014 de Fortaleza, efluentes dá 1,67. Isso reflete o inventário antigo, não o modelo.

### 3.2 Erro relativo frente ao potencial do plano, por setor

Erro = (sintético − plano) / plano. Plano = soma das ações de redução, sem compensação.

| Setor | Fortaleza: plano 2030 (t) | sintético (t) | erro | Recife: plano 2050 (t) | sintético (t) | erro |
|---|---|---|---|---|---|---|
| Transportes | 704.000 | 87.828 | −88% | 318.000 | 53.843 | −83% |
| Energia estacionária | 482.000 | 11.706 | −98% | 1.307.700 | 7.177 | −99% |
| Resíduos sólidos | 887.000 | 240.052 | −73% | 575.900 | 145.244 | −75% |
| Efluentes | 30.000 | 97.671 | +226% | 289.000 | 68.939 | −76% |
| Total | 3.020.000 | 437.258 | −85% | 3.355.500 | 275.203 | −92% |

A soma do plano do Recife supera as emissões de 2017 em energia, resíduos e efluentes, porque as metas são medidas contra o crescimento tendencial até 2050. Por isso o erro do Recife mede sobretudo a diferença de horizonte.

### 3.3 Pares ação do plano × medidas do modelo

| Município | Par | Plano (t) | Sintético (t) | Sintético / plano |
|---|---|---|---|---|
| Fortaleza | BRT (medidas 1, 2) | 38.000 | 14.109 | 0,37 |
| Fortaleza | Faixas exclusivas (3) | 287.000 | 5.697 | 0,02 |
| Fortaleza | Trilhos: metrô × VLT/VLP (9, 10) | 14.000 | 3.640 | 0,26 |
| Fortaleza | Rede cicloviária (11, 12) | 5.000 | 1.485 | 0,30 |
| Fortaleza | Eletrificação da frota (4–8) | 59.000 | 62.898 | 1,07 |
| Fortaleza | Eletricidade renovável × FV distribuída (13) | 224.000 | 10.689 | 0,05 |
| Fortaleza | Eficiência energética × LED (14) | 72.000 | 1.017 | 0,01 |
| Fortaleza | Resíduos sólidos (18, 19) | 887.000 | 240.052 | 0,27 |
| Fortaleza | Efluentes, ETEs (20) | 30.000 | 97.671 | 3,26 |
| Recife | Eletricidade renovável × FV distribuída (13) | 650.000 | 6.553 | 0,01 |
| Recife | Redução de consumo × LED (14) | 145.700 | 624 | 0,004 |
| Recife | Resíduos sólidos (18, 19) | 575.900 | 145.244 | 0,25 |
| Recife | Efluentes (20) | 289.000 | 68.939 | 0,24 |
| Recife | Mudança modal (1, 3, 9–12) | 203.000 | 11.967 | 0,06 |
| Recife | Eletrificação do transporte público (2, 4, 5) | 115.000 | 22.045 | 0,19 |
| Serra Talhada | Iluminação pública LED (14) | 156,23 | 30,96 | 0,20 |

O único par em que as duas fontes concordam é a eletrificação da frota em Fortaleza (+7%). O par de iluminação LED em Serra Talhada é o único com correspondência direta fora de A1: o modelo dá um quinto do valor do plano.

### 3.4 τ de Kendall

| Município | τ por medida (pares) | n | τ por setor | n |
|---|---|---|---|---|
| Fortaleza | 0,22 | 9 | 0,33 | 4 |
| Recife | 0,20 | 6 | −0,33 | 4 |
| Serra Talhada | não calculável | 1 | — | — |

Os dois τ por medida são positivos e baixos. Com 6 a 9 pares não há como distinguir isso de zero. A ordenação é por potencial; os planos não trazem custo, então não há τ para a ordem de mérito por MAC.

## 4. Limitações

1. **Os planos não medem o mesmo que a MACC.** O potencial dos planos é redução frente a um cenário tendencial do ano-alvo, num cenário "ambicioso" de neutralidade, e inclui medidas fora da alçada municipal (biodiesel, eficiência de motores, matriz elétrica). A MACC do Rio soma projetos concretos na escala base, para 2030. Parte do erro de −85% é diferença de conceito, não erro de transferência.
2. **Horizontes diferentes.** Fortaleza tem 2030; Recife só 2050.
3. **Anos de inventário diferentes**: 2014 a 2023, contra o modelo com Censo 2022 e a Tabela 2 do Rio de 2026. Fortaleza 2020 e Curitiba 2020 são anos de pandemia.
4. **GWP.** Recife usa AR4 (CH₄ = 25); Fortaleza 2018/2020, São Paulo e Curitiba usam AR5 (CH₄ = 28); Fortaleza 2014, Serra Talhada e Extrema não informam. A diferença pesa em resíduos e efluentes, que são quase só metano. Nada foi convertido.
5. **Escopos GPC.** Os inventários são BASIC (escopos 1 e 2, mais escopo 3 de resíduos). O total do Recife inclui parcela fora do BASIC em transportes. Curitiba calcula resíduos por compromisso de metano; os demais não informam o método no trecho lido. IPPU e AFOLU ficam de fora em todos.
6. **Correspondência provisória.** Os pares de `correspondencia_medidas.csv` são julgamento meu a partir dos nomes das ações, com qualidade marcada (boa, média, fraca). Três dos nove pares de Fortaleza são fracos (metrô × VLT, eletricidade renovável × solar distribuída, eficiência energética × LED).
7. **Cobertura do modelo.** Cinco das 22 medidas não têm potencial no v1 (15, 16, 17, 21, 22) e ficam fora das somas.
8. **Leitura das fontes.** Os números foram lidos por extração automática do texto dos PDFs, sem acesso aos arquivos (o download direto está bloqueado nesta sessão). Valores em gráficos ou tabelas-imagem não foram lidos. Convém conferir cada linha no PDF antes de citar na tese.
9. **Independência.** Fortaleza e Recife têm planos da mesma família metodológica. Nenhum controle tem curva de custo própria.

## 5. O que falta para uma validação de verdade

1. **Controles fora de A1 com potencial quantificado.** Hoje há um (A3) com uma única ação. Procurar municípios médios com plano e cenários em tCO₂e, e ao menos um em A2, A4 e A5–A7. Onde não houver plano, usar o SEEG Municípios para o teste de razão em todos os 5.570 municípios.
2. **Potenciais por ação de São Paulo, Curitiba, Belo Horizonte e Salvador**, lidos dos PDFs completos (PlanClima SP, PlanClima Curitiba, PREGEE, PMAMC).
3. **Um controle com MACC própria** (custo por medida), para testar a ordem de mérito. Sem isso, H2 só é testada quanto ao volume.
4. **Harmonização**: converter tudo para um GWP, um ano e o mesmo recorte GPC antes de comparar; separar resíduos sólidos de efluentes em São Paulo e Curitiba.
5. **Comparar só o comparável**: restringir os planos às ações de alçada municipal e ao horizonte 2030, e validar a correspondência ação × medida com quem conhece as fichas do Anexo III.
6. **Critério de aceite para H2**, definido antes de rodar o v2: por exemplo, erro por setor dentro de ±50% e τ ≥ 0,5 em pelo menos dois arquétipos.
7. **Reprocessar com o v2**: `python validacao.py --modelo <csv do v2> --rotulo v2`. O teste de razão em Serra Talhada e São Paulo deve entrar nos critérios do verificador (teto local pelas emissões do subsetor).

## Arquivos desta entrega

| Arquivo | Conteúdo |
|---|---|
| `controles.csv` | Inventários e potenciais dos planos, uma linha por valor, com fonte |
| `correspondencia_medidas.csv` | Pares ação do plano × medidas do modelo (provisório) |
| `validacao.py` | Funções `erro_relativo`, `tau_kendall`, `razao_potencial_emissoes`, `comparar` |
| `_monta_controles.py` | Gera os dois CSV de entrada a partir dos valores transcritos |
| `saidas/comparacao_v1.csv` | Resultado por município, setor e ano de inventário |
| `saidas/comparacao_v1_pares.csv` | Resultado por par ação × medidas, com postos |

## Fontes

- [Fortaleza — Plano Local de Ação Climática (ICLEI/Prefeitura)](https://americadosul.iclei.org/wp-content/uploads/sites/19/2021/06/20-fortaleza-acaoclimat-digital-copy-1.pdf)
- [Fortaleza — 4º Inventário de Emissões de GEE (ano-base 2018)](https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/4_Inventario_de_Emissoes_de_GEE_2018_R-C40_1.pdf)
- [Fortaleza — 5º Inventário de Emissões de GEE (ano-base 2020)](https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/5_Inventario_de_Emissoes_de_GEE_2020_R-C40_1.pdf)
- [Recife — Inventário de Emissões de GEE (ICLEI)](https://americadosul.iclei.org/wp-content/uploads/sites/19/2020/12/10-recife-inventarioogee-iclei.pdf)
- [Recife — Plano Local de Ação Climática (PLAC)](https://americadosul.iclei.org/wp-content/uploads/sites/19/2020/12/plac-recife-digital-v5.pdf)
- [Serra Talhada — Plano Local de Ação Climática](https://serratalhada.pe.gov.br/site/wp-content/uploads/2023/08/Plano-Local-de-Acao-Climatica-de-Serra-Talhada-SITE-1.pdf)
- [São Paulo — Síntese do inventário GPC 2023](https://prefeitura.sp.gov.br/documents/d/meio_ambiente/sintese-do-inventario-gpc-2023-final-em-2026-07-07-1-pdf)
- [Curitiba — Inventário de Emissões de GEE 2017–2020](https://mid.curitiba.pr.gov.br/2025/00461419.pdf)
- [Extrema — Programa Extrema no Clima](https://www.extrema.mg.gov.br/wp-content/uploads/2023/03/Programa_Extrema-_no_Clima_v2.pdf)
- [Belo Horizonte — Revisão do PREGEE (sem valores em tCO₂e na página)](https://prefeitura.pbh.gov.br/meio-ambiente/revisao-do-plano-de-reducao-de-emissoes-de-gases-de-efeito-estufa)
- [Belo Horizonte — 9º Inventário (dados em painel Power BI)](https://prefeitura.pbh.gov.br/meio-ambiente/9o-inventario-de-emissoes-de-gases-de-efeito-estufa)
- [Salvador — Sumário do inventário de GEE (não acessado)](https://sustentabilidade.salvador.ba.gov.br/wp-content/uploads/2024/06/SUMÁRIO-IEGEE-SALVADOR-1.pdf)
- [São Paulo — página do PlanClima SP (potenciais por ação não localizados)](https://prefeitura.sp.gov.br/web/planclimasp)
