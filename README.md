# 🌱💧 Ky por fase da soja no Brasil

### Quanto a soja perde quando falta água, fase por fase, em todas as regiões produtoras do país

![Modelo](https://img.shields.io/badge/modelo-DSSAT%204.8.2%20CROPGRO--Soybean-2f6b3c)
![Python](https://img.shields.io/badge/python-3.13-3776AB)
![Simulações](https://img.shields.io/badge/simula%C3%A7%C3%B5es-68.510-orange)
![Pontos](https://img.shields.io/badge/pontos-224-blue)
![Revista](https://img.shields.io/badge/revista-Agrometeoros%20(Embrapa%2FSBAgro)-8a2be2)
![Status](https://img.shields.io/badge/status-manuscrito%20em%20prepara%C3%A7%C3%A3o-yellow)

> Este repositório traz o código, os dados processados, as figuras e o manuscrito do artigo
> **"Coeficiente de resposta da produtividade ao déficit hídrico por fase da soja no Brasil"**,
> em preparação para a revista **[Agrometeoros](https://apct.sede.embrapa.br/agrometeoros)**
> (Embrapa e Sociedade Brasileira de Agrometeorologia).

![Mapas do Ky por fase](figuras/fig2_mapas.png)

---

## 🎯 A pergunta

O **Ky**, coeficiente de resposta da produtividade ao déficit hídrico (Doorenbos e Kassam, FAO 33),
diz quanto a produtividade cai para cada unidade de evapotranspiração perdida:

```
1 − Ya/Ym = Ky · (1 − ETa/ETm)
```

- **Ya, Ym:** produtividade real e produtividade sem falta de água.
- **ETa, ETm:** evapotranspiração real e máxima.

No Brasil, o Ky da soja usado no manejo da irrigação, em modelos de estimativa de safra e em
estudos de risco ainda é o **valor genérico da FAO**, obtido em poucos ensaios. Para a soja
brasileira não existe:

- um mapa do Ky **por fase**;
- com **cultivares brasileiras**;
- com as **datas de semeadura que o produtor de fato usa**.

## 🧪 O que foi feito

Um **ensaio de abrigo móvel virtual**, repetido em todo o país com o modelo CSM-CROPGRO-Soybean:

1. **Potencial:** a soja cresce irrigada, sem nenhum estresse hídrico. Daí saem Ym, os estádios
   (R1, R5, R7, R8) e a ETm diária.
2. **Déficit em uma fase:**
   - antes da fase, a mesma irrigação do potencial;
   - na fase, a chuva é cortada e a irrigação repõe 0, 25, 50 ou 75% da ETm;
   - depois, o solo é recarregado e a cultura volta a ficar sem estresse.
3. **Ky da fase:** é a inclinação da reta entre a quebra de produtividade e o déficit de ET da
   fase.

![Esquema do ensaio](figuras/fig1_esquema.png)

| | |
|---|---|
| **Modelo** | DSSAT 4.8.2 CROPGRO-Soybean, rodado em Python pelo [DSSATTools](https://github.com/daquinterop/Py_DSSATTools) 3.0.2 |
| **Pontos** | 224 pontos de uma grade de 1° nas regiões produtoras, de 2,5° S a 32,5° S |
| **Safras** | 2000/01 a 2023/24, num total de 4.030 safras simuladas |
| **Clima** | BR-DWGD diário (Xavier et al., 2022) |
| **Solo** | 3 perfis (argiloso, argiloarenoso, franco-arenoso), dominante pela textura do MapBiomas |
| **Cultivar e semeadura** | Coeficientes calibrados por grupo de maturação relativa; GMR e data de semeadura **efetivos**, estimados por satélite (MODIS) |
| **Fases** | Vegetativa (S a R1), floração e formação de vagens (R1 a R5), enchimento de grãos (R5 a R7), maturação (R7 a R8) |
| **Simulações** | 4.030 potenciais + 64.480 com déficit, em 5,2 h com 4 processos |

## 📊 Principais resultados

| Fase | Ky simulado (mediana e intervalo interquartil) | FAO 33* |
|---|---|---|
| Vegetativa (S a R1) | **0,28** (0,23 a 0,35) | 0,2 |
| Floração (R1 a R5) | **0,91** (0,83 a 1,01) | 0,8 |
| Enchimento (R5 a R7) | **1,39** (1,32 a 1,44) | 1,0 |
| Maturação (R7 a R8) | **0,00** (0,00 a 0,09) | 0,2 |

\* Valores da FAO ainda a conferir na fonte.

- 🔥 **O enchimento de grãos é a fase mais sensível em todas as regiões.** O Ky fica 35 a 42%
  acima do valor da FAO.
- 🗺️ **O valor da FAO fica fora do intervalo interquartil em 77 a 100% dos pontos,** conforme a
  fase.
- 🧱 **O solo é o fator principal da variação.**
  - No franco-arenoso, o Ky é 0,37 na fase vegetativa e 1,31 no enchimento.
  - No argiloso, é 0,22 e 1,46.
- 📉 **O Ky não é constante.** No enchimento, vai de 1,28 com déficit severo a 1,65 com reposição
  de 50% da ETm.

![Ky por fase e região](figuras/fig3_regioes.png)

## 🗂️ Estrutura do repositório

```
ky_br/
├── README.md              este arquivo
├── planejamento.md        plano da pesquisa, decisões e registro de cada etapa
├── literatura.md          revisão de literatura (Ky da soja, ensaios, Ky por modelo)
├── requirements.txt       pacotes Python
├── src/
│   ├── base.py            entradas (clima, solo, cultivar) e uma rodada do DSSAT com saídas diárias
│   ├── ensaio.py          o ensaio virtual: potencial, déficit por fase, recarga e ajuste do Ky
│   ├── rodar_pontos.py    roda o ensaio em paralelo para pontos × safras
│   ├── figuras.py         figuras do artigo (8,5 ou 17,5 cm, 300 dpi, vírgula decimal)
│   └── figura_prototipo.py figura do teste em 3 pontos
├── resultados/
│   ├── prototipo/         teste em 3 pontos (MT, PR, RS) × 24 safras
│   └── nacional_dom/      rodada nacional (solo dominante)
│       ├── ensaio.csv         uma linha por ponto × safra × fase × nível de déficit
│       ├── ky.csv             Ky ajustado por ponto × safra × fase (com R²)
│       ├── ky_com_fatores.csv Ky com ETm, duração da fase, GMR, semeadura e solo
│       └── tabela_ky_*.csv    tabelas por região e por solo
├── figuras/               figuras do artigo (PNG e PDF)
└── artigo/
    ├── gerar_artigo.js        gera o manuscrito em Word a partir do texto e das tabelas
    └── ky_soja_agrometeoros.docx  manuscrito no formato da Agrometeoros
```

## ▶️ Como reproduzir

> ⚠️ **Dependência externa.** As entradas vêm do projeto
> [CROPGRO_soybean_br](https://github.com/fcoliveira-utfpr/CROPGRO_soybean_br): cultivares
> calibradas, GMR e semeadura efetivos, solos e clima Xavier. O clima Xavier não está no git
> daquele repositório. `src/base.py` espera uma cópia local em `~/Python/DSSAT/calibracao_mg`
> (variável `ORIGEM`).

```bash
# 1. ambiente
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. DSSAT no macOS: o DSSATTools traz executáveis para Linux e Windows.
#    Compile o DSSAT 4.8.2 e substitua .venv/lib/python3.13/site-packages/DSSATTools/bin/dscsm048

# 3. teste em 3 pontos (~5 min com 4 processos)
.venv/bin/python src/rodar_pontos.py prototipo 4 -54.5,-13.5 -53.5,-24.5 -52.5,-28.5

# 4. rodada nacional (~5 h com 4 processos; retoma de onde parou)
.venv/bin/python src/rodar_pontos.py nacional_dom 4

# 5. figuras
.venv/bin/python src/figuras.py nacional_dom

# 6. manuscrito em Word
cd artigo && npm install && node gerar_artigo.js
```

## 📝 Sobre o artigo

| | |
|---|---|
| **Revista** | Agrometeoros (Embrapa e SBAgro) |
| **Idioma** | Português, com resumo e abstract |
| **Formato** | Word, Times 12, espaço duplo, linhas numeradas, até 25 páginas, referências ABNT |
| **Situação** | Primeira versão completa; faltam conferir valores da FAO, completar referências e incluir autores |

**Pendências antes da submissão:**

- [ ] Conferir os valores de Ky da soja na FAO 33 e na FAO 66.
- [ ] Completar volume, páginas e DOI das referências marcadas com [CONFERIR].
- [ ] Citar a calibração brasileira e o GMR efetivo com DOI. A revista não aceita dados não
  publicados.
- [ ] Rodar com os 3 solos ponderados (hoje é só o solo dominante).
- [ ] Inserir autores, afiliações e financiamento.
- [ ] Decidir a posição de tabelas e figuras. Hoje estão no texto; as normas pedem no final.

**Próximos passos:**

- Página interativa (GitHub Pages) com o Ky de cada ponto.
- Escala para todos os municípios com os emuladores da biblioteca
  [cropemu](https://github.com/fcoliveira-utfpr/emulator_crop).

## 🙏 Agradecimentos

CAPES, Fundação Araucária e Universidade Tecnológica Federal do Paraná (UTFPR), Campus Santa
Helena.

## 📬 Contato

Universidade Tecnológica Federal do Paraná (UTFPR), Campus Santa Helena, PR.
Dúvidas e sugestões pelas [issues](../../issues) do repositório.
