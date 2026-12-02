# Relatório do agente DADOS

Data da coleta: 01/12/2026. Todas as bases foram obtidas pelo Chrome do usuário (o shell do container não alcança IBGE, SEEG nem gov.br) e trazidas ao container sem alteração. Nenhum valor foi estimado ou inventado.

## Resumo

| Base | Situação | Arquivo processado | Municípios | Referência |
|---|---|---|---|---|
| SEEG Municípios | obtida | `processados/seeg_municipios.csv` | 5.571 | SEEG 14.0, ano 2025 |
| Frota SENATRAN | obtida | `processados/frota_municipios.csv` | 5.571 | outubro/2026 |
| REGIC 2018 | obtida (cópia do Wayback Machine do arquivo oficial) | `processados/regic_municipios.csv` | 5.570 classificados + 1 sem classificação | 2018 |
| Censo 2022 + PIB (SIDRA) | obtida | `processados/censo_pib_oficial.csv` | 5.570 | Censo 2022; PIB 2021 |

Originais em `brutos/novos/`. Scripts reprodutíveis em `scripts/` (rodar em ordem, 01 a 05). CSV em UTF-8 com BOM, separador vírgula, chave `codigo_ibge`.

## 1. SEEG Municípios

- Fonte: SEEG – Sistema de Estimativa de Emissões e Remoções de Gases de Efeito Estufa, Observatório do Clima, coleção 14.0 (última atualização informada na página: 09/11/2026).
- Página: https://seeg.eco.br/dados/ → "CO2e resumido" (planilha municipal em CO2e GWP-AR5).
- Arquivo: `Dados-municipais-resumido-CO2e-GWP-AR5-14.0.xlsx` (229 MB). O link da página aponta para `https://seeg.obass.haus/wp-content/uploads/2026/11/Dados-municipais-resumido-CO2e-GWP-AR5-14.0.xlsx`; o mesmo caminho responde em `https://seeg.eco.br/wp-content/uploads/2026/11/...`.
- Métrica: **tCO2e, GWP-AR5**. Série 1970–2025; ano mais recente: **2025**.
- Extração: a aba "Dados" (334.339 linhas) foi lida em fluxo e gravada em `brutos/novos/seeg14_municipios_dados_2020_2025.csv.gz` (todas as dimensões, anos 2020–2025).
- Chave: a coluna "ID Território" é "1" + código IBGE de 7 dígitos.

### Definição das colunas

Só entram linhas do tipo "Emissão" (emissões brutas). Remoções, "Emissão NCI"/"Remoção NCI" (não contabilizadas no inventário) e bunkers ficam fora.

| Coluna | Definição |
|---|---|
| `emis_energia` | setor Energia do SEEG, **incluindo transportes** |
| `emis_transportes` | subconjunto de Energia: categoria "Transportes" |
| `emis_residuos`, `emis_ippu`, `emis_agro`, `emis_mut` | setores Resíduos, Processos Industriais, Agropecuária, Mudança de Uso da Terra e Floresta |
| `emis_total` | soma dos cinco setores (= energia + resíduos + ippu + agro + mut; não somar transportes de novo) |
| extras | `emis_transp_passageiros`, `emis_transp_carga`, `emis_res_efluentes_domesticos`, `emis_res_disposicao_final`, `emis_energia_edificacoes`, `remocoes_mut` (negativa) |

`seeg_municipios.csv` traz só 2025. `seeg_municipios_2020_2025.csv` traz 2020–2025 com as mesmas colunas.

### Checagem contra valores publicados (2025, MtCO2e)

| Setor | Planilha (todas as linhas) | Divulgado pelo OC (imprensa, out/2026) |
|---|---|---|
| Mudança de uso da terra (bruta) | 814,3 | 814 |
| Agropecuária | 626,3 | 626 |
| Energia | 426,8 | 427 |
| Processos industriais | 94,4 | 94 |
| Resíduos | 95,8 | 96 |
| Total bruto | 2.057,5 | 2.060 |
| Total líquido (emissão + remoção) | 1.405,5 | 1.410 |

Resíduos 2024: 92,4 Mt (divulgado: 92). Efluentes domésticos 2024: 25,18 Mt, igual ao valor do SEEG 13 usado no README (25,2 Mt). Disposição final 2024: 59,7 Mt no SEEG 14, contra 63,1 Mt do SEEG 13 citado no README: a coleção mudou, e a checagem de cima para baixo deve passar a usar o SEEG 14.

### Problemas de qualidade

1. **Parte das emissões não está alocada a municípios.** A planilha traz linhas "NA (UF)" (ID terminado em 00000) e uma linha "BR". Elas ficam fora do CSV municipal. Detalhe em `processados/seeg_checagem_nacional.csv`:

| Grupo (2025) | Nacional (Mt) | Soma dos municípios (Mt) | Não alocado |
|---|---|---|---|
| Energia | 426,8 | 332,0 | 22% |
| – Transportes | 228,1 | 223,0 | 2% |
| – Edificações | 29,6 | 20,9 | 29% |
| Processos industriais | 94,4 | 35,8 | 62% |
| Resíduos | 95,8 | 92,1 | 4% |
| – Efluentes domésticos | 25,3 | 25,3 | 0% |
| – Disposição final | 62,7 | 62,7 | 0% |
| Agropecuária | 626,3 | 626,3 | 0% |
| MUT | 814,3 | 814,3 | 0% |
| Total | 2.057,5 | 1.900,5 | 8% |

   O não alocado de Energia é sobretudo indústria (47,5 Mt), produção de combustíveis (32,1 Mt) e residencial (8,3 Mt). IPPU municipal é pouco confiável como indicador (62% fora). Para o critério de aceite 2 (teto por subsetor), efluentes domésticos, disposição final e transportes estão praticamente completos.

2. **Valores negativos em resíduos.** 24 municípios têm `emis_residuos` < 0 (soma de −8,2 Mt; mínimo −1,73 Mt em 3509007, Caieiras/SP), todos por `emis_res_disposicao_final` negativa; em 11 deles o `emis_total` também fica negativo. São municípios que sediam aterros: a hipótese é que o SEEG credita ali a recuperação de metano e debita a geração no município de origem do resíduo, mas isso **não foi confirmado** na nota metodológica. Tratar antes de usar como teto por município (o teto nacional não é afetado).

3. O total divulgado na imprensa não informa a métrica de GWP; a coincidência dos números por setor indica GWP-AR5.

## 2. Frota de veículos (SENATRAN)

- Fonte: SENATRAN/Ministério dos Transportes, "Frota por Município e Tipo", **outubro/2026** (mês mais recente publicado).
- Página: https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-Senatran/frota-de-veiculos-2026
- Arquivo: https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-Senatran/frota-de-veiculos-2026-2/frota_por_municipio_e_tipo_outubro_2026.xlsx/@@download/file
- Colunas do contrato: `automoveis` (AUTOMOVEL), `motocicletas` (MOTOCICLETA, sem motonetas), `onibus`, `micro_onibus`, `caminhoes` (CAMINHAO, sem caminhão-trator), `total` (TOTAL da planilha, todos os 21 tipos). Extras ao final: `motonetas`, `caminhoes_trator`, `caminhonetes`, `camionetas`, `utilitarios`.

Checagens:
- 5.572 linhas na planilha; 5.571 casadas com código IBGE; 1 linha descartada ("MUNICIPIO NAO INFORMADO", SP, 4 veículos).
- Total da planilha: 133.826.988 veículos; total no CSV: 133.826.984. A soma dos tipos é igual ao TOTAL em todas as linhas.
- Brasil: 66,0 milhões de automóveis, 31,5 milhões de motocicletas, 776 mil ônibus, 475 mil micro-ônibus, 3,27 milhões de caminhões. Rio de Janeiro: 3.411.591 veículos, 18.740 ônibus.

Problemas de qualidade:
- A planilha não traz código IBGE. O casamento foi por UF + nome normalizado; 36 grafias divergentes foram resolvidas uma a uma em `scripts/frota_alias.json`. Três são mudanças de nome e não de grafia: Boa Saúde/RN → Januário Cicco (2405306), Santarém/PB → Joca Claudino (2513653), São Domingos de Pombal/PB → São Domingos (2513968).
- É frota registrada (RENAVAM), não frota circulante: inclui veículos antigos fora de uso e veículos emplacados em município diferente do de circulação (locadoras e frotas).

## 3. REGIC 2018

- Fonte: IBGE, Regiões de Influência das Cidades 2018, base tabular: `REGIC2018_Cidades_v2.xlsx` (hierarquia por Cidade) e `REGIC2018_Arranjos_Populacionais_v2.xlsx` (municípios de cada arranjo).
- URL oficial: https://geoftp.ibge.gov.br/organizacao_do_territorio/divisao_regional/regioes_de_influencia_das_cidades/Regioes_de_influencia_das_cidades_2018_Resultados_definitivos/base_tabular/
- **Origem efetiva dos arquivos:** o geoftp.ibge.gov.br não carregou em 3 tentativas e www.ibge.gov.br devolveu erro 502. Os arquivos vieram das cópias do Wayback Machine do endereço oficial (capturas de 25/10/2021 e 27/10/2021): `https://web.archive.org/web/20211025201320id_/<URL oficial>/REGIC2018_Cidades_v2.xlsx` e `.../20211027104720id_/.../REGIC2018_Arranjos_Populacionais_v2.xlsx`. No arquivo de Cidades, a tentativa direta ao geoftp e a do Wayback correram ao mesmo tempo e só um arquivo chegou; a origem mais provável é o Wayback. SHA-256 de `REGIC2018_Cidades_v2.xlsx`: `69f22a28ff44671e8570f3065ad2a0a2fa7df4b1c5170a45bcf22f4d28baf7ce`. Vale conferir com o arquivo oficial quando o site do IBGE voltar.
- Regra: a unidade do REGIC é a Cidade (município isolado ou Arranjo Populacional). Cada município de um arranjo recebe a hierarquia do arranjo; `em_arranjo_populacional` = 1 marca esses casos e `cod_cidade_regic` dá o município núcleo.
- `nivel_ordem`: 1 = Grande Metrópole Nacional (1A), 2 = Metrópole Nacional (1B), 3 = Metrópole (1C), 4–6 = Capital Regional A/B/C, 7–8 = Centro Sub-Regional A/B, 9–10 = Centro de Zona A/B, 11 = Centro Local. Extras: `nivel_codigo`, `cod_cidade_regic`, `nome_cidade_regic`, `em_arranjo_populacional`, `status`.

Checagens:
- 4.899 Cidades, como na publicação: 15 metrópoles (1+2+12), 97 capitais regionais (9+24+64), 352 centros sub-regionais (96+256), 398 centros de zona (147+251), 4.037 centros locais.
- 960 municípios em 289 arranjos, sem duplicidade; todas as Cidades foram usadas.
- Municípios por nível: 214 em metrópoles, 308 em capitais regionais, 496 em centros sub-regionais, 437 em centros de zona, 4.115 em centros locais.

Problemas de qualidade:
- Boa Esperança do Norte/MT (5101837, instalado em 2025) não existe no REGIC 2018: fica com nível vazio e `status` = "sem classificação no REGIC 2018".
- Município periférico de arranjo metropolitano aparece como metrópole (ex.: os 37 municípios do arranjo de São Paulo têm ordem 1). Para os arquétipos, considerar usar `em_arranjo_populacional` e o núcleo junto com o nível.

## 4. Censo 2022 e PIB dos Municípios (SIDRA)

- Fonte: IBGE, API de dados agregados (`https://servicodados.ibge.gov.br/api/v3/agregados/...`), nível N6, todos os municípios. As URLs exatas de cada consulta estão gravadas dentro de `brutos/novos/sidra_censo2022_pib_municipios.json`; os metadados das tabelas, em `sidra_metadados_tabelas.json`.

| Coluna | Tabela | Definição |
|---|---|---|
| `populacao`, `area_km2`, `densidade_hab_km2` | 4714 | variáveis 93, 6318, 614 (2022) |
| `pct_pop_urbana` | 9923 | população urbana / total |
| `pct_esgoto_rede` | 6805 | domicílios com "rede geral, rede pluvial ou fossa ligada à rede" / total |
| `pct_agua_rede` | 6803 | domicílios que possuem ligação à rede geral **e a utilizam como forma principal** / total |
| `pct_lixo_coletado` | 6892 | "Coletado" (no domicílio + caçamba) / total |
| `taxa_alfabetizacao` | 9543 | pessoas de 15 anos ou mais, total |
| `pib_mil_reais`, `pct_vab_agro` | 5938 | PIB 2021 (R$ mil correntes); VAB agropecuária / VAB total, 2021 |
| `pib_per_capita` | derivada | PIB 2021 / população 2022 (R$ correntes) |
| `log_pib_per_capita`, `log_densidade` | derivadas | log10 |
| `esgoto_adequado` | derivada | 1 se `pct_esgoto_rede` >= 50 |

A tabela 9543 não estava na lista do pedido, mas é a origem da taxa de alfabetização da base anterior.

Checagens:
- 5.570 municípios, nenhum valor ausente. Os 32 municípios do Censo que faltavam na compilação do GitHub agora estão cobertos.
- Nos 5.538 municípios comuns, todas as 14 colunas numéricas coincidem com `brutos/base_saneamento_2022.csv` (diferença máxima de 0,01 ponto percentual, por arredondamento). A compilação do GitHub era fiel à fonte e as definições acima são as mesmas dela.
- Somas nacionais: população 203.080.756 (Censo 2022); PIB 2021 R$ 9.012 bilhões; PIB 2023 R$ 10.943 bilhões.

Problemas de qualidade e observações:
- Boa Esperança do Norte/MT (5101837) não existe no Censo 2022 nem no PIB: continua sem dados (é o 33º município "faltante" da base preliminar e não tem solução nesta fonte). Sua população e território estão contidos, nessas bases, nos municípios de que foi desmembrado (não conferi quais são).
- PIB em reais correntes de 2021, não em R$ de 2025 como pede o contrato para valores monetários: mantive a unidade da base anterior e não apliquei deflator.
- `censo_pib_oficial_extras.csv` (fora do contrato): `pib_mil_reais_2023` (PIB 2023 já publicado; o VAB por atividade de 2023 ainda vem como "..." na API), `pct_vab_industria` (2021, candidato a substituir o emprego industrial de 2010) e `pct_agua_rede_com_ligacao` (inclui quem tem ligação mas usa outra fonte principal).
- `pct_esgoto_rede` mede ligação à rede, não tratamento (ver observação do README sobre o esgoto do Rio).

## O que não foi feito

- Não baixei a "Tabela geral" nacional do SEEG nem a pasta de CSV por cidades (Google Drive): a planilha resumida já contém as linhas não alocadas e fecha com os totais divulgados.
- Busca por cópias no GitHub: o `gh` do container não tem conta vinculada e as buscas na web não acharam cópia confiável; segui direto para as fontes oficiais.

## Navegador

Abri apenas abas novas, sem login, CAPTCHA ou aceite de termos. Arquivos que ficaram em a pasta Downloads do computador do autor: `Dados-municipais-resumido-CO2e-GWP-AR5-14.0.xlsx`, `frota_por_municipio_e_tipo_outubro_2026.xlsx`, `REGIC2018_Cidades_v2.xlsx`, `REGIC2018_Arranjos_Populacionais_v2.xlsx`, `sidra_censo2022_pib_municipios.json`, `sidra_metadados_tabelas.json`. Duas abas abertas por mim podem ter ficado abertas porque saíram do grupo antes de eu conseguir fechá-las (página "Frota de Veículos - 2026" do gov.br e uma página do Wayback Machine); podem ser fechadas.
