# Contrato entre agentes — estudo MACC + MCDA + arquétipos (v2)

Raiz do estudo: /home/claude/estudo (container na nuvem). Leia README.md antes de tudo.
Língua dos arquivos e relatórios: português. Não apague nem altere arquivos de outros agentes; cada agente escreve só nas suas pastas.
Nunca invente dado. Valor estimado ou provisório leva coluna `status` = "provisório" e coluna `fonte`. Se uma fonte não puder ser obtida, registre em seu RELATORIO.md e siga.
Chave de município: `codigo_ibge` (inteiro, 7 dígitos). Unidades: tCO2e/ano, R$ de 2025, habitantes. CSV em UTF-8 com BOM (utf-8-sig), separador vírgula.
Estado atual (v1): 22 medidas (ids 1–22, ver 03_modelagem/scripts/04_planilhas_metodos_e_modelo.py, lista MED e dict T2), arquétipos A1–A7 em 03_modelagem/saidas/arquetipos_municipios_preliminar.csv, MACC sintética linear em 05_macc_sintetica.py.

## Entregas por agente
- DADOS -> 01_dados/brutos/novos/ (arquivos originais) e 01_dados/processados/:
  - seeg_municipios.csv: codigo_ibge, ano, emis_energia, emis_transportes (se separável), emis_residuos, emis_ippu, emis_agro, emis_mut, emis_total (tCO2e, GWP informado no relatório)
  - frota_municipios.csv: codigo_ibge, ano_mes, automoveis, motocicletas, onibus, micro_onibus, caminhoes, total
  - regic_municipios.csv: codigo_ibge, nivel_hierarquia (texto), nivel_ordem (inteiro)
  - censo_pib_oficial.csv (opcional, se der): mesmas colunas de base_saneamento_2022.csv, incluindo os 33 municípios faltantes
  - 01_dados/RELATORIO_DADOS.md
- TRANSFERENCIA -> 03_modelagem/v2/:
  - medidas_unitarias.csv: id, medida, unidade_fisica (ex. ônibus, luminária, habitante atendido, t RSU/dia), qtd_escala_base_rio, qtd_teto_scaleup_rio, abatimento_unitario_t_por_unidade, mac_r_por_t, capex_unitario (se houver), indicador_estoque_local (nome de coluna municipal que dá o estoque/teto local, ou "pendente"), fonte (ficha/tabela/página), status
  - RELATORIO_TRANSFERENCIA.md (inclui proposta de como estimar o estoque local de cada medida com os dados do agente DADOS)
- MCDA -> 05_mcda/:
  - mcda.py (módulo importável: ahp_pesos(matriz)->pesos+RC; promethee2(matriz, pesos, sentidos, funcoes)->fluxo líquido; topsis(...); smaa(matriz_ou_amostrador, n)->aceitabilidade por posição; monte_carlo_macc(...) que gera distribuições de MAC e abatimento para alimentar a SMAA)
  - matriz_desempenho.csv: id, medida, C1..C6 (C1=MAC e C2=abatimento vêm do modelo; C3–C6 em escala ordinal 1–5 com colunas fonte_C3.. e status="provisório")
  - perfis_pesos.csv: perfil, C1..C6, status ("ilustrativo — não elicitado")
  - testes (test_mcda.py) e RELATORIO_MCDA.md
- VALIDACAO -> 04_validacao/:
  - controles.csv: codigo_ibge, municipio, setor, emissoes_inventario_t, ano, potencial_plano_t (se houver), fonte_url
  - validacao.py (funções: erro relativo por setor; tau de Kendall da ordenação) e RELATORIO_VALIDACAO.md
- INTEGRADOR (onda 2) -> 03_modelagem/v2/, 06_ferramenta/, README.md
- VERIFICADOR (onda 2) -> 00_coordenacao/VERIFICACAO.md

## Critérios de aceite (o verificador checa)
1. Rio de Janeiro (3304557): o modelo v2 reproduz o potencial da Tabela 2 de cada medida calculável (tolerância 1%).
2. Soma nacional por medida não excede as emissões do subsetor no SEEG (esgoto <= efluentes domésticos; resíduos <= disposição de RSU; transportes <= transportes).
3. Excel, Python e aplicação web dão o mesmo potencial para 5 municípios de teste (1500602, 3304557, 5107925, 3145208, 4322400), tolerância 0,5%.
4. Zero erros de fórmula nas planilhas (recalc do skill xlsx).
5. mcda.py passa nos testes; PROMETHEE II confere com um exemplo calculado à mão; pesos AHP com RC correto.
6. Todo valor provisório/ilustrativo está rotulado; nenhum julgamento de especialista inventado.
