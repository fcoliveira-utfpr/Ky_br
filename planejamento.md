# Ky por fase da soja para o Brasil: DSSAT (DSSATTools) e emulador cropemu

Planejamento da pesquisa e do artigo. Versão 2: 01/12/2026. Substitui a versão 1 do mesmo dia, que usava só
o emulador e déficit pela chuva.

## Decisões

| Item | Decisão |
|---|---|
| Cálculo do Ky | **DSSAT 4.8 CROPGRO-Soybean rodado direto pelo DSSATTools 3**, com déficit imposto **só na fase** |
| Déficit | **Abrigo virtual + níveis:** irrigado em todo o ciclo, exceto na fase *i*; na fase *i*, a chuva é zerada e a reposição é de 0, 25, 50, 75 e 100% da ETm. O Ky é a inclinação da reta. |
| Base | **Reuso do CROPGRO_soybean_br:** 224 pontos, clima Xavier (BR-DWGD), 3 solos MapBiomas ponderados, cultivares BR calibradas por GMR (`SBGRO048_BR.CUL`) |
| Semeadura e GMR | **Efetivos do MODIS** por ponto-safra, de 2000/01 a 2023/24 |
| Papel do cropemu | **Escalar** o Ky dos 224 pontos para todos os municípios produtores. Antes, validar o Ky do emulador contra o Ky do DSSAT nos pontos. |
| Fases | As 4 da FAO-33, definidas pelos estádios do próprio DSSAT (3.2) |
| Revista | **Agrometeoros**, em português |
| Comparação com campo | Só com a literatura: Ky publicados |
| Página | GitHub Pages no estilo do atlas do CROPGRO_soybean_br, com clique em ponto ou município |

## 1. Conceito

Doorenbos & Kassam (FAO-33, 1979), retomado no FAO-56:

    1 − Ya/Ym = Ky_i · (1 − ETa_i/ETm_i)

- **Ym:** produtividade sem deficiência hídrica.
- **ETm_i, ETa_i:** ET máxima e ET real **na fase i**.
- **Ya:** produtividade quando falta água só na fase *i*.
- **Valores de referência para soja na FAO-33:** vegetativa ≈ 0,2; floração ≈ 0,8; formação da produção
  ≈ 1,0; maturação ≈ 0,2; ciclo ≈ 0,85. Conferir na fonte antes de citar.

**Lacuna.** O Ky por fase da soja usado no Brasil é único, genérico e vem de ensaios dos anos 1970. Não
há estimativa da sua variação no país, com cultivares brasileiras e com as datas de semeadura e os GMR
praticados. Ensaios de campo com abrigo móvel são caros e locais. O modelo calibrado permite fazer o
ensaio virtual em todo o país, e o emulador o estende a cada município.

## 2. Objetivo e perguntas

**Objetivo.** Estimar e mapear o Ky por fase da soja no Brasil com o CROPGRO-Soybean calibrado para
cultivares brasileiras, estendê-lo aos municípios com o emulador cropemu e disponibilizar os resultados
numa página interativa.

- **P1.** Quanto o Ky por fase varia entre regiões e safras? Quanto ele se afasta da FAO-33?
- **P2.** O que explica a variação: demanda atmosférica da fase (ETo, VPD), temperatura, CAD do solo,
  GMR, data de semeadura?
- **P3.** A relação é linear (Ky constante) ou o Ky muda com a intensidade do déficit?
- **P4.** O emulador reproduz o Ky do DSSAT? Onde ele acerta e onde erra?

## 3. Método

### 3.1 Base (do CROPGRO_soybean_br)

- **Pontos:** os 224 pontos da grade (Battisti & Sentelhas, 2019), com área de soja.
- **Clima:** Xavier (BR-DWGD) diário. ET de referência por Priestley–Taylor, como no projeto de origem.
  Avaliar FAO-56 Penman–Monteith como sensibilidade.
- **Solo:** os 3 perfis MapBiomas ponderados pela textura (`perfis_solo_mapbiomas_soja2016.csv`).
- **Cultivar:** `SBGRO048_BR.CUL`, cultivar do ponto (`BR0001`–`BR0224`) ou genérica pelo GMR efetivo
  (`BRG050`–`BRG095`).
- **Safras:** de 2000/01 a 2023/24 (24 safras). Semeadura e GMR efetivos por ponto-safra
  (`coefficients_point_season.csv`).
- **Executável:** DSSAT 4.8.2 compilado para macOS (`~/Python/dssat-csm-os/build/bin/dscsm048`), no lugar
  do binário do DSSATTools. Usar pasta de execução curta.

### 3.2 Fases (estádios do DSSAT)

| Fase FAO-33 | Janela no DSSAT |
|---|---|
| Vegetativa | semeadura → R1 |
| Floração e formação de vagens | R1 → R5 (no protótipo, R3–R5 sozinho, com ~8 d, não gerou déficit de ET) |
| Enchimento de grãos | R5 → R7 |
| Maturação | R7 → R8 |

As datas dos estádios vêm da rodada potencial (sem déficit). O déficit pode atrasar ou adiantar a
fenologia, então registrar e discutir essa mudança.

### 3.3 Ensaio virtual por ponto-safra

1. **Potencial (P):** irrigação automática que mantém o solo sem estresse.
   - Saídas: Ym, datas dos estádios e ETm diária (`ET.OUT`).
   - Aceite: fator de estresse hídrico (`SWFAC`, `TURFAC` do `PlantGro.OUT`) igual a 1 no ciclo todo.
2. **Déficit na fase i, nível r** (r = 0, 25, 50, 75% da ETm repostos):
   - **Antes da fase:** a mesma irrigação de P, datada. O estado do solo fica idêntico ao de P até a janela.
   - **Na fase:** chuva zerada, por *ENVIRONMENT MODIFICATIONS* do FileX (RAIN × 0 entre as datas) ou por
     arquivo de clima modificado (verificar no protótipo o que o DSSATTools suporta). A irrigação diária é
     r × ETm_P.
   - **Depois da fase:** recarga do perfil até a capacidade de campo no primeiro dia e, em seguida, a
     irrigação de P.
   - Aceite: `SWFAC` ≈ 1 fora da janela. Se não for, ajustar a recarga.
3. **Sequeiro real (S):** só para contexto, ligando ao Yw/Yp do projeto de origem.
4. **Estimativa do Ky:**
   - Para cada ponto-safra-fase, regredir 1 − Ya/Ym contra 1 − ETa_i/ETm_i nos 5 níveis (com o 100%),
     com a reta passando pela origem. O Ky_i é a inclinação.
   - Guardar o R² e a curvatura para responder P3.
   - ETa_i e ETm_i vêm da soma do `ET.OUT` na janela.

**Volume.** 224 pontos × 24 safras × (1 + 4 fases × 4 níveis + 1) ≈ 97 mil rodadas.
- Juntar vários tratamentos num FileX por ponto-safra, como no `dssat_direto.py`, e rodar em paralelo.
- Estimativa: algumas horas. Medir no protótipo.
- Sensibilidade, numa subamostra: GMR ± 1 e cultivar genérica × cultivar do ponto.

### 3.4 Escala para os municípios com o cropemu (P4)

**Validação nos 224 pontos, com as mesmas entradas:**
- clima Xavier passado como DataFrame;
- solo do ponto (`training_soil`);
- cultivar BR convertida por `Emulator.cultivar_from_dssat`;
- semeadura efetiva.

**Ky do emulador.** O emulador só tem irrigação para a safra toda e ET só da safra. Por isso o Ky do
emulador é calculado pelo experimento virtual de clima:
- irrigado → Ym;
- chuva zerada na fase *i* → Ya;
- ETm_i aproximada por Kc × ETo da fase.

**Comparação Ky emulador × Ky DSSAT:** RMSE, viés e R², por fase e região. Sinalizar as entradas fora do
domínio (`out_of_domain`, `rare_inputs`).

**Decisão de escala (definida antes, pelo resultado da validação):**
- **Emulador aprovado** (erro do Ky menor que a variação espacial que se quer mostrar): Ky por município
  produtor (IBGE-PAM) com o emulador. Clima Xavier no centroide (`centroides_municipios.csv`), solo
  MapBiomas, GMR e semeadura do ponto mais próximo ou interpolados.
- **Emulador reprovado:** escalar por interpolação espacial ou GAM dos Ky do DSSAT. O resultado negativo
  do emulador também entra no artigo, como limite de uso da biblioteca.

### 3.5 Análise

- **Mapas:** mediana e intervalo interquartil (entre safras) do Ky de cada fase, nos pontos e nos
  municípios.
- **Desvio em relação à FAO-33:** fração de pontos onde o valor tabelado fica fora do intervalo
  interquartil.
- **Fatores (P2):** GAM ou modelo misto do Ky_i contra ETo, VPD e temperatura da fase, CAD do solo, GMR,
  data de semeadura e latitude, com efeito aleatório do ponto.
- **Linearidade (P3):** Ky do déficit leve (75%) × Ky do déficit severo (0%).
- **Literatura:** comparar com os Ky publicados (FAO-33 e estudos brasileiros).

## 4. Página (GitHub Pages)

No estilo do atlas do CROPGRO_soybean_br, estática:

- mapa com a camada de pontos (DSSAT) e a de municípios (emulador);
- seletores de fase e de estatística (mediana, intervalo interquartil, desvio da FAO-33);
- ao clicar aparecem:
  - Ky por fase × FAO-33;
  - distribuição entre safras;
  - reta 1 − Ya/Ym × 1 − ETa/ETm com os níveis de déficit;
  - GMR e semeadura efetivos;
- download do CSV.

Os dados são pré-calculados por script do repositório e depositados no Zenodo com DOI.

## 5. Artigo (Agrometeoros)

- Português; até 25 páginas; Word, Times 12, espaço duplo, linhas numeradas.
- Título com até 15 palavras. Resumo com até 200 palavras. De 3 a 6 termos para indexação.
- **Seções:** Introdução, Material e Métodos, Resultados e Discussão, Conclusões, Agradecimentos,
  Referências (ABNT; cerca de 70% de periódicos dos últimos 10 anos).
- As normas na página têm data de 2015. Conferir a versão atual.
- **Citação de trabalhos não publicados.** A revista não aceita citar dados não publicados nem trabalhos
  no prelo. A calibração BR e o GMR/semeadura do MODIS (CROPGRO_soybean_br) e o cropemu ainda não estão
  publicados. Saídas possíveis:
  - os artigos de origem saem antes;
  - os dados e o software ganham DOI no Zenodo e são citados como conjunto de dados ou software;
  - o Material e Métodos descreve o essencial da calibração.
- **Título provisório:** "Coeficiente de resposta da produtividade da soja ao déficit hídrico por fase
  no Brasil" (12 palavras).
- **Figuras previstas:**
  1. Esquema do ensaio virtual.
  2. Exemplo de um ponto: lâminas, SWFAC por tratamento e reta do Ky.
  3. Mapas do Ky por fase.
  4. Desvio em relação à FAO-33 e fatores.
  5. Validação do emulador e mapa municipal.
  6. Página.

## 6. Etapas

| # | Etapa | Produto |
|---|---|---|
| 1 | Revisão: Ky da soja (FAO-33, ensaios brasileiros com déficit por fase, Ky em modelos), ZARC | `literatura.md` |
| 2 | Ambiente: DSSATTools 3 com o `dscsm048` do macOS; trazer os dados do CROPGRO_soybean_br (clima Xavier, solos, CUL/ECO, semeadura/GMR) | `.venv`, `dados/` |
| 3 | **Protótipo em 3 pontos** (MT, PR, RS; 2 safras): implementar 3.3 e checar aceite (SWFAC), exclusão de chuva e tempo por rodada | notebook + figura 2 |
| 4 | Rodada nos 224 pontos | `resultados/ky_pontos.parquet` |
| 5 | Validação do emulador e decisão de escala | figura 5, tabela |
| 6 | Municípios | `resultados/ky_municipios.csv` |
| 7 | Análises e figuras | figuras 3 e 4 |
| 8 | Página GitHub Pages | site |
| 9 | Redação (Agrometeoros), Zenodo | manuscrito |

## 7. Riscos

- **Exclusão de chuva no DSSATTools:** se não houver *ENVIRONMENT MODIFICATIONS*, usar um arquivo `.WTH`
  por tratamento (mais arquivos, mesmo resultado).
- **Recarga depois da fase:** se ficar estresse residual, ele contamina o Ky. O critério SWFAC fora da
  janela resolve.
- **Fases curtas** (R1–R3 tem cerca de 10 a 15 dias): déficit pequeno, denominador pequeno, Ky instável.
  Reportar a incerteza e, se preciso, juntar floração e vagens.
- **Domínio do emulador:** foi treinado com NASA POWER, SoilGrids e cultivares próprias. Com as entradas
  BR ele pode sair do domínio. A validação nos pontos mede isso.
- **Citação de trabalhos não publicados** (seção 5).

## 8. Registro

### 01/12/2026: protótipo (3 pontos × 24 safras, solo dominante)

**Código:**
- `src/base.py`: entradas do projeto de origem e uma rodada do DSSAT com saídas diárias.
- `src/ensaio.py`: protocolo e ajuste do Ky.
- `src/rodar_pontos.py`: execução em paralelo.
- `src/figura_prototipo.py`: figura do protótipo.
- Resultados em `resultados/prototipo/`.

**Ambiente:** `.venv` (Python 3.13, DSSATTools 3.0.2) com o `dscsm048` do macOS copiado da origem.

**Verificações:**
- **Potencial sem estresse:** irrigação automática com IMDEP 15 cm, ITHRL 95%, IRAMT 5 mm.
  - Gatilhos mais profundos pioram o estresse.
  - Restam 1 a 2 dias de WSGD em solo franco-arenoso (MT), sem efeito na produtividade. É limitação de
    absorção sob alta demanda, que nenhuma irrigação remove.
- **Replay:** o potencial com a irrigação reproduzida por eventos datados é idêntico ao automático
  (3710 = 3710 kg/ha).
- **Estresse fora da janela:** medido como excesso sobre o potencial. Foi maior que 0,05 em 12 de 1.152
  rodadas (máximo de 0,06).
- **Custo:** 1.152 rodadas de déficit em 4,9 min com 4 processos. A rodada nacional (4.030 ponto-safras,
  solo dominante) deve levar cerca de 4,6 h; com os 3 solos, cerca de 9 h.

**Ky por fase (mediana entre safras):**

| Ponto | Vegetativa | Floração (R1–R5) | Enchimento (R5–R7) | Maturação (R7–R8) |
|---|---|---|---|---|
| MT (-54,5; -13,5) | 0,34 | 0,89 | 1,30 | 0,10 |
| PR (-53,5; -24,5) | 0,22 | 1,10 | 1,44 | 0,00 |
| RS (-52,5; -28,5) | 0,26 | 0,90 | 1,46 | 0,00 |
| FAO-33 (conferir) | 0,2 | 0,8 | 1,0 | 0,2 |

**Leituras iniciais:**
- O padrão da FAO-33 aparece.
- O enchimento passa de 1 e é maior no Sul.
- Na maturação, o Ky é ≈ 0 no Sul: no CROPGRO, a produtividade quase não responde depois de R7.
- A vegetativa tem o pior ajuste linear (R² mediano de 0,75).

**Pendências:**
- Usar os 3 solos ponderados.
- Fazer a sensibilidade ao GMR.
- Conferir os valores da FAO-33 na fonte.

### 01/12/2026: rodada nacional (solo dominante) e primeira versão do artigo

**Execução:** 224 pontos, 4.030 ponto-safras e 64.480 tratamentos com déficit, em 5,2 h com 4 processos.
- Saídas: `resultados/nacional_dom/` (`ensaio.csv`, `ky.csv`, `ky_com_fatores.csv`, tabelas por região e
  por solo).
- Verificações:
  - estresse fora da janela maior que 0,05 em 3,7% dos tratamentos;
  - Ky indefinido em 1,3% dos casos na floração e em 14,6% na maturação.

**Ky mediano no Brasil (intervalo interquartil):**

| Fase | Ky |
|---|---|
| Vegetativa | 0,28 (0,23–0,35) |
| Floração (R1–R5) | 0,91 (0,83–1,01) |
| Enchimento (R5–R7) | 1,39 (1,32–1,44) |
| Maturação (R7–R8) | 0,00 |

**Fatores (P2):**
- O solo é o fator principal. No franco-arenoso, o Ky é mais alto na vegetativa e mais baixo no
  enchimento.
- Na floração, o Ky cai com o GMR e sobe em direção ao Norte.
- A demanda atmosférica tem efeito fraco.
- Parcela da variância entre pontos: 63% (vegetativa), 46% (floração) e 71% (enchimento).

**Intensidade (P3):** no enchimento, o Ky vai de 1,28 com reposição de 0% a 1,65 com reposição de 50%.

**Figuras:** `figuras/fig1` a `fig5`, geradas por `src/figuras.py`.

**Artigo:** `artigo/ky_soja_agrometeoros.docx`, gerado por `artigo/gerar_artigo.js`, no formato da
Agrometeoros. Os marcadores [CONFERIR] e [INSERIR] estão pendentes:
- valores da FAO-33;
- volumes e DOIs de parte das referências;
- referências da calibração, do MODIS e do DSSATTools;
- autores e financiamento.

**Próximos passos:**
- Rodada com os 3 solos ponderados.
- Página GitHub Pages.
- Escala aos municípios com o cropemu (validação nos 224 pontos).
