# Literatura: Ky da soja

Busca no Consensus em 01/12/2026. Os resumos foram lidos; os PDFs ainda não. Conferir todos os números no
texto completo antes de citar.

## Referência clássica

- **Doorenbos & Kassam (1979), FAO-33.** Ky por fase. Os valores para soja que usamos de memória
  (vegetativa 0,2; floração 0,8; formação 1,0; maturação 0,2; ciclo 0,85) **ainda não foram conferidos**.
- **Steduto et al. (2012), FAO-66:** atualização. Conferir se traz valores de soja.

## Ensaios de campo com déficit por fase (soja)

| Estudo | Local | Fases | Ky | Observação |
|---|---|---|---|---|
| Farias et al. (2024), *Scientia Agricola* | Cerrado (irrigação subsuperficial, maio–ago 2019 e 2021) | V2–R1 / R1–R5 / R5–R7 | 0,12 / 0,36 / 0,57; ciclo 1,16 | **Mesmas fases do nosso ensaio.** Quebra de 40% (R1–R5) e 34% (R5–R7). Há versão anterior no SSRN (2022) |
| Rosadi et al. (2005), *J. Rainwater Catchment Syst.* | Lampung, Indonésia | S1–S4 | 0,96 / 0,42 / 0,46 / 1,20 | Vegetativa inicial e enchimento/maturação inicial mais sensíveis |
| Cîmpeanu et al. (2011), *J. Food Agric. Environ.* | Sérvia | por fase | (ver texto) | Defende Ky local em vez do tabelado |
| Pejić et al. (2024), *Ital. J. Agron.* | Vojvodina, Sérvia | ciclo | 0,69 e 0,71 | Clima temperado |
| Akbari (2012) | Mazandaran, Irã | ciclo | 0,87 | Floração é a fase mais sensível |
| Ahmed et al. (2016), *Bangladesh J. Sci. Res.* | Bangladesh | ciclo | 0,87 | |
| Cui et al. (2018), *Agric. Water Manage.* | Huaibei, China (vasos) | 4 fases | curva em S | **A sensibilidade de cada fase muda com a intensidade do déficit** (nossa P3) |
| Nunes et al. (2016), Alves et al. (2021), *RBEAA* | Tocantins / Cerrado | vegetativa, reprodutiva | sem Ky | Déficit controlado por fase |

## Ky da soja no Brasil fora de ensaios de campo

- **Battisti et al. (2014), *Experimental Agriculture*:**
  - 101 cultivares em 17 locais do Sul;
  - modelo FAO–zona agroecológica;
  - Ky calibrado da fase floração/formação de 0,78 a 0,97, conforme a tolerância da cultivar.
- **Giovanella et al. (2024):**
  - Paraná, subtropical úmido, 7 estações, 9 anos;
  - balanço hídrico + produtividade observada;
  - Ky de 0,00 (estabelecimento), 0,49 (vegetativa), 0,52 (reprodutiva) e 0,32 (maturação); ciclo 0,66.
  - Periódico de menor impacto.

## Ky por modelo de cultura / variação espacial (método)

- **Kuschel-Otárola et al. (2020), *Water*:**
  - Ky por fase com o AquaCrop-OS, sob condições locais (clima, solo, semeadura, manejo);
  - aplicado a milho, beterraba e trigo, não à soja;
  - **precedente direto do nosso método** (ensaio virtual com modelo).
- **Li et al. (2010), *Irrigation Science*:**
  - mapa do Ky de trigo na bacia do Haihe (China);
  - Ky cresce exponencialmente com a ETo;
  - Ky > 1 na maior parte da bacia;
  - interpolação por krigagem residual. Útil para P2 e para a escala aos municípios.
- **Heidari Motlagh et al. (2026), *Agric. Water Manage.*:**
  - Ky de cana por satélite (CWSI) e aprendizado de máquina;
  - variação espaço-temporal de 0,2 a 1,63;
  - o valor da FAO-66 superestima.

## O que isso significa para o artigo

1. **Ky por fase acima de 1 no enchimento:**
   - nosso protótipo deu 1,3–1,5;
   - os ensaios brasileiros com abrigo dão valores menores (Farias: 0,57);
   - o ensaio de Farias foi de inverno, com irrigação subsuperficial e um nível de déficit.
   - Discutir: ensaio de campo × modelo, intensidade do déficit (Cui et al., 2018) e a forma como cada um mede
     ETa e ETm.
2. **Lacuna:**
   - Não há mapa nacional do Ky por fase da soja.
   - Os estudos brasileiros são pontuais (1 local, 1 a 2 safras) ou usam modelo simples com Ky calibrado
     (Battisti).
   - O método com modelo de processos (Kuschel-Otárola) não foi aplicado à soja nem em escala nacional.
3. **Revista:** a Agrometeoros pede cerca de 70% de referências de periódicos dos últimos 10 anos. A lista acima
   já tem 2016–2026 suficiente.

## A buscar

- FAO-33 e FAO-66: tabela da soja (valores exatos).
- Ky da soja no ZARC e no seguro agrícola (Embrapa, MAPA): qual valor é usado.
- Battisti & Sentelhas (2015, 2017, 2019): Ky e modelos de soja no Brasil.
- Ensaios com abrigo móvel em soja no Sul (UFSM, UFRGS, Embrapa Trigo).
