# Analise de Dados do NBB (Novo Basquete Brasil)

Analise exploratoria dos dados historicos do **NBB** (Novo Basquete Brasil) abrangendo as temporadas de **2008-09 a 2021-22**. O projeto responde **15 perguntas analiticas** utilizando **Pandas** e **PostgreSQL**, gerando insights sobre jogadores, equipes e tendencias da principal liga de basquete do Brasil.

---

## Sobre os Dados

| Arquivo | Descricao | Registros |
|---------|-----------|-----------|
| `Base_NBB.csv` | Estatisticas individuais dos jogadores por temporada | ~3.500 registros, 70 colunas |
| `Classificao.csv` | Classificacao final dos times por temporada | ~220 registros |
| `Descrio Variveis.csv` | Dicionario das variaveis | 32 variaveis |

**Fonte:** [Kaggle - NBB Stats All Seasons](https://www.kaggle.com/datasets/gabrielpastorello/novo-basquete-brasil-nbb-stats-all-seasons)

### Principais variaveis

| Sigla | Significado |
|-------|-------------|
| PTS | Pontos |
| RT / RD / RO | Rebotes (total / defensivos / ofensivos) |
| AS | Assistencias |
| BR | Bolas recuperadas |
| TO | Tocos |
| ER | Erros |
| EF | Eficiencia |
| DD / TD | Duplos-duplos / Triplos-duplos |
| 2P% / 3P% / LL% | Aproveitamento de 2pts / 3pts / lances livres |
| JO | Numero de partidas |
| MVP | Jogador mais valioso da temporada (0 ou 1) |

> Cada variavel possui versao `_TOTAL` (acumulado na temporada) e `_PORJOGO` (media por jogo).

---

## 15 Perguntas e Respostas

Cada pergunta e respondida com duas abordagens: **Pandas** (Python) e **PostgreSQL**.

---

### Pergunta 1: Quais sao os 10 jogadores com maior total de pontos acumulados em todas as temporadas do NBB?

**Objetivo:** Identificar os maiores pontuadores historicos da liga.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> top_pontuadores = (
>     df.groupby('Jogador')['PTS_TOTAL']
>     .sum()
>     .sort_values(ascending=False)
>     .head(10)
>     .reset_index()
>     .rename(columns={'PTS_TOTAL': 'Pontos_Acumulados'})
> )
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador", SUM("PTS_TOTAL") AS pontos_acumulados
> FROM base_nbb
> GROUP BY "Jogador"
> ORDER BY pontos_acumulados DESC
> LIMIT 10;
> ```

</details>

**Insight:** Os maiores pontuadores combinam longevidade (muitas temporadas) com alto volume ofensivo, revelando os nomes mais marcantes do NBB.

---

### Pergunta 2: Qual jogador registrou o maior numero de duplos-duplos em uma unica temporada? E de triplos-duplos?

**Objetivo:** Encontrar os jogadores mais versateis da historia da liga.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> max_dd = df.loc[df['DD_TOTAL'].idxmax(), ['Jogador', 'Equipe', 'Temporada', 'DD_TOTAL']]
> max_td = df.loc[df['TD_TOTAL'].idxmax(), ['Jogador', 'Equipe', 'Temporada', 'TD_TOTAL']]
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador", "Equipe", "Temporada", "DD_TOTAL"
> FROM base_nbb ORDER BY "DD_TOTAL" DESC LIMIT 1;
>
> SELECT "Jogador", "Equipe", "Temporada", "TD_TOTAL"
> FROM base_nbb ORDER BY "TD_TOTAL" DESC LIMIT 1;
> ```

</details>

**Insight:** Duplos e triplos-duplos indicam jogadores que impactam o jogo em multiplas dimensoes simultaneamente.

---

### Pergunta 3: Quais sao os 5 jogadores com maior media de assistencias por jogo (minimo 20 jogos)?

**Objetivo:** Revelar os verdadeiros armadores da liga, com filtro para evitar distorcoes de amostras pequenas.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> top_assistentes = (
>     df[df['JO_TOTAL'] >= 20]
>     .nlargest(5, 'AS_PORJOGO')
>     [['Jogador', 'Equipe', 'Temporada', 'AS_PORJOGO', 'JO_TOTAL']]
> )
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador", "Equipe", "Temporada", "AS_PORJOGO", "JO_TOTAL"
> FROM base_nbb
> WHERE "JO_TOTAL" >= 20
> ORDER BY "AS_PORJOGO" DESC
> LIMIT 5;
> ```

</details>

**Insight:** Armadores de elite sao pecas fundamentais, demonstrando capacidade excepcional de criacao de jogo.

---

### Pergunta 4: Como evoluiu a media de arremessos de 3 pontos tentados e o aproveitamento ao longo das temporadas?

**Objetivo:** Verificar se o NBB seguiu a tendencia global de aumento no volume de bolas de tres.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> evolucao_3p = (
>     df[df['JO_TOTAL'] >= 10]
>     .groupby('Temporada')
>     .agg(
>         media_3pt_tentados=('3PT_PORJOGO', 'mean'),
>         media_aproveitamento_3p=('3P%_PORJOGO', 'mean')
>     ).round(2)
> )
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Temporada",
>        ROUND(AVG("3PT_PORJOGO")::numeric, 2) AS media_3pt_tentados,
>        ROUND(AVG("3P%_PORJOGO")::numeric, 2) AS media_aproveitamento_3p
> FROM base_nbb
> WHERE "JO_TOTAL" >= 10
> GROUP BY "Temporada"
> ORDER BY "Temporada";
> ```

</details>

**Insight:** A evolucao reflete mudancas taticas no basquete brasileiro, similar ao que ocorreu na NBA.

---

### Pergunta 5: Quantos jogadores foram MVP em mais de uma temporada? Quais sao e quais suas medias?

**Objetivo:** Identificar a elite absoluta do NBB.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> mvp_multi = (
>     df[df['MVP'] == 1.0]
>     .groupby('Jogador')
>     .agg(
>         total_mvps=('MVP', 'count'),
>         temporadas=('Temporada', lambda x: ', '.join(x)),
>         media_pts=('Pts_PORJOGO', 'mean'),
>         media_reb=('RT_PORJOGO', 'mean'),
>         media_ast=('AS_PORJOGO', 'mean')
>     )
>     .query('total_mvps > 1')
>     .sort_values('total_mvps', ascending=False)
> )
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador", COUNT(*) AS total_mvps,
>        STRING_AGG("Temporada", ', ' ORDER BY "Temporada") AS temporadas,
>        ROUND(AVG("Pts_PORJOGO")::numeric, 2) AS media_pts,
>        ROUND(AVG("RT_PORJOGO")::numeric, 2) AS media_reb,
>        ROUND(AVG("AS_PORJOGO")::numeric, 2) AS media_ast
> FROM base_nbb
> WHERE "MVP" = 1.0
> GROUP BY "Jogador"
> HAVING COUNT(*) > 1
> ORDER BY total_mvps DESC;
> ```

</details>

**Insight:** Jogadores com multiplos MVPs revelam o perfil estatistico necessario para dominar a liga.

---

### Pergunta 6: Qual a correlacao entre eficiencia por jogo e pontos por jogo?

**Objetivo:** Explorar se eficiencia se resume a pontuacao ou se existem jogadores de "impacto silencioso".

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> filtro = df[df['JO_TOTAL'] >= 15]
> correlacao = filtro['EF_PORJOGO'].corr(filtro['Pts_PORJOGO'])
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT CORR("EF_PORJOGO", "Pts_PORJOGO") AS correlacao
> FROM base_nbb
> WHERE "JO_TOTAL" >= 15;
> ```

</details>

**Insight:** Correlacao alta indica que pontuacao e o principal driver de eficiencia, mas jogadores com alta EF e baixo PTS mostram que rebotes, assistencias e defesa tambem geram impacto.

---

### Pergunta 7: Quais jogadores tiveram a melhor relacao bolas recuperadas / erros?

**Objetivo:** Medir a "limpeza" defensiva dos jogadores.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> df_bre = df[(df['JO_TOTAL'] >= 15) & (df['ER_TOTAL'] > 0)].copy()
> df_bre['BR_ER_ratio'] = (df_bre['BR_TOTAL'] / df_bre['ER_TOTAL']).round(2)
> top_br_er = df_bre.nlargest(10, 'BR_ER_ratio')
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador", "Equipe", "Temporada",
>        ROUND(("BR_TOTAL"::numeric / "ER_TOTAL"), 2) AS br_er_ratio
> FROM base_nbb
> WHERE "JO_TOTAL" >= 15 AND "ER_TOTAL" > 0
> ORDER BY br_er_ratio DESC
> LIMIT 10;
> ```

</details>

**Insight:** Uma alta razao BR/ER indica defensores inteligentes que criam turnovers sem comprometer a posse.

---

### Pergunta 8: Os times campeoes possuiam o jogador mais eficiente da temporada?

**Objetivo:** Testar se desempenho individual excepcional se traduz em titulos.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> mais_eficiente = (
>     df[df['JO_TOTAL'] >= 15]
>     .loc[df[df['JO_TOTAL'] >= 15].groupby('Temporada')['EF_TOTAL'].idxmax()]
> )
> campeoes = df_class[df_class['Classificacao'] == 1][['Equipe', 'Temporada']]
> comp = mais_eficiente.merge(campeoes, on='Temporada', how='left')
> comp['No_Campeao'] = comp['Equipe_x'] == comp['Equipe_y']
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH mais_eficiente AS (
>     SELECT DISTINCT ON ("Temporada") "Jogador", "Equipe", "Temporada", "EF_TOTAL"
>     FROM base_nbb WHERE "JO_TOTAL" >= 15
>     ORDER BY "Temporada", "EF_TOTAL" DESC
> ),
> campeoes AS (
>     SELECT "Equipe" AS equipe_campea, "Temporada"
>     FROM classificacao WHERE "Classificacao" = 1
> )
> SELECT me.*, c.equipe_campea, (me."Equipe" = c.equipe_campea) AS no_campeao
> FROM mais_eficiente me LEFT JOIN campeoes c ON me."Temporada" = c."Temporada";
> ```

</details>

**Insight:** Quando o jogador mais eficiente nao esta no campeao, reforca que basquete e fundamentalmente coletivo.

---

### Pergunta 9: Qual a correlacao entre media de pontos do elenco e aproveitamento do time?

**Objetivo:** Medir se times com jogadores que marcam mais individualmente vencem mais.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> media_time = df[df['JO_TOTAL'] >= 10].groupby(['Equipe', 'Temporada'])['Pts_PORJOGO'].mean().reset_index()
> merge = media_time.merge(df_class, on=['Equipe', 'Temporada'])
> corr = merge['Pts_PORJOGO'].corr(merge['AP(%)'])
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH media_time AS (
>     SELECT "Equipe", "Temporada", AVG("Pts_PORJOGO") AS media_pts
>     FROM base_nbb WHERE "JO_TOTAL" >= 10
>     GROUP BY "Equipe", "Temporada"
> )
> SELECT CORR(mt.media_pts, c."AP(%)") AS correlacao
> FROM media_time mt
> JOIN classificacao c ON mt."Equipe" = c."Equipe" AND mt."Temporada" = c."Temporada";
> ```

</details>

**Insight:** Correlacao baixa sugere que defesa e coletividade pesam mais que ataque individual.

---

### Pergunta 10: Times do top-4 possuem mais bolas recuperadas? Defesa ativa e diferencial?

**Objetivo:** Verificar se a pressao defensiva e um diferencial mensuravel entre os melhores times.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> br_time = df.groupby(['Equipe', 'Temporada'])['BR_TOTAL'].sum().reset_index()
> merge = br_time.merge(df_class, on=['Equipe', 'Temporada'])
> merge['Top4'] = merge['Classificacao'] <= 4
> merge.groupby('Top4')['BR_TOTAL'].mean()
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH br_equipe AS (
>     SELECT "Equipe", "Temporada", SUM("BR_TOTAL") AS br_total
>     FROM base_nbb GROUP BY "Equipe", "Temporada"
> )
> SELECT CASE WHEN c."Classificacao" <= 4 THEN 'Top 4' ELSE 'Demais' END AS grupo,
>        ROUND(AVG(b.br_total)::numeric, 2) AS media_br
> FROM br_equipe b
> JOIN classificacao c ON b."Equipe" = c."Equipe" AND b."Temporada" = c."Temporada"
> GROUP BY grupo;
> ```

</details>

**Insight:** Se o top-4 tem significativamente mais roubos de bola, a defesa ativa e um diferencial competitivo.

---

### Pergunta 11: Quais jogadores estao no top-10 de pontos E assistencias por jogo na mesma temporada?

**Objetivo:** Identificar os jogadores mais completos ofensivamente.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> f = df[df['JO_TOTAL'] >= 20].copy()
> f['rank_pts'] = f.groupby('Temporada')['Pts_PORJOGO'].rank(ascending=False, method='min')
> f['rank_ast'] = f.groupby('Temporada')['AS_PORJOGO'].rank(ascending=False, method='min')
> duplo_top10 = f[(f['rank_pts'] <= 10) & (f['rank_ast'] <= 10)]
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH ranked AS (
>     SELECT *,
>         RANK() OVER (PARTITION BY "Temporada" ORDER BY "Pts_PORJOGO" DESC) AS rank_pts,
>         RANK() OVER (PARTITION BY "Temporada" ORDER BY "AS_PORJOGO" DESC) AS rank_ast
>     FROM base_nbb WHERE "JO_TOTAL" >= 20
> )
> SELECT "Jogador", "Equipe", "Temporada", "Pts_PORJOGO", "AS_PORJOGO"
> FROM ranked WHERE rank_pts <= 10 AND rank_ast <= 10;
> ```

</details>

**Insight:** Jogadores que pontuam e distribuem em alto nivel sao pecas-chave para qualquer equipe.

---

### Pergunta 12: Qual jogador teve a maior consistencia de pontos entre temporadas?

**Objetivo:** Encontrar jogadores confiaveis ao longo de multiplas temporadas (menor desvio padrao).

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> consistencia = (
>     df[df['JO_TOTAL'] >= 15]
>     .groupby('Jogador')
>     .agg(temporadas=('Temporada', 'count'), media_pts=('Pts_PORJOGO', 'mean'),
>          desvio_pts=('Pts_PORJOGO', 'std'))
>     .query('temporadas >= 4 and media_pts >= 5')
>     .sort_values('desvio_pts').head(10)
> )
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador", COUNT(*) AS temporadas,
>        ROUND(AVG("Pts_PORJOGO")::numeric, 2) AS media_pts,
>        ROUND(STDDEV("Pts_PORJOGO")::numeric, 2) AS desvio_pts
> FROM base_nbb WHERE "JO_TOTAL" >= 15
> GROUP BY "Jogador"
> HAVING COUNT(*) >= 4 AND AVG("Pts_PORJOGO") >= 5
> ORDER BY desvio_pts ASC LIMIT 10;
> ```

</details>

**Insight:** Baixo desvio padrao indica nivel previsivel e confiavel de pontuacao temporada apos temporada.

---

### Pergunta 13: Existe uma "idade de ouro" do NBB? Qual temporada teve o nivel tecnico mais elevado?

**Objetivo:** Criar um indice composto para avaliar a qualidade da liga ao longo do tempo.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> nivel = df[df['JO_TOTAL'] >= 15].groupby('Temporada').agg(
>     media_ef=('EF_PORJOGO', 'mean'), media_pts=('Pts_PORJOGO', 'mean'),
>     media_2p=('2P%_PORJOGO', 'mean'), media_3p=('3P%_PORJOGO', 'mean')
> )
> # Normalizar min-max e somar para indice composto
> for col in ['media_ef', 'media_pts', 'media_2p', 'media_3p']:
>     nivel[f'{col}_n'] = (nivel[col] - nivel[col].min()) / (nivel[col].max() - nivel[col].min())
> nivel['indice'] = nivel[[c for c in nivel.columns if c.endswith('_n')]].sum(axis=1)
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH stats AS (
>     SELECT "Temporada", AVG("EF_PORJOGO") AS ef, AVG("Pts_PORJOGO") AS pts,
>            AVG("2P%_PORJOGO") AS p2, AVG("3P%_PORJOGO") AS p3
>     FROM base_nbb WHERE "JO_TOTAL" >= 15 GROUP BY "Temporada"
> ),
> mm AS (
>     SELECT MIN(ef) AS mn_ef, MAX(ef) AS mx_ef, MIN(pts) AS mn_pts, MAX(pts) AS mx_pts,
>            MIN(p2) AS mn_2p, MAX(p2) AS mx_2p, MIN(p3) AS mn_3p, MAX(p3) AS mx_3p
>     FROM stats
> )
> SELECT s."Temporada", ROUND((
>     (s.ef-mm.mn_ef)/NULLIF(mm.mx_ef-mm.mn_ef,0) +
>     (s.pts-mm.mn_pts)/NULLIF(mm.mx_pts-mm.mn_pts,0) +
>     (s.p2-mm.mn_2p)/NULLIF(mm.mx_2p-mm.mn_2p,0) +
>     (s.p3-mm.mn_3p)/NULLIF(mm.mx_3p-mm.mn_3p,0)
> )::numeric, 3) AS indice
> FROM stats s, mm ORDER BY indice DESC;
> ```

</details>

**Insight:** O indice composto permite comparar a qualidade tecnica de diferentes eras do NBB de forma normalizada.

---

### Pergunta 14: Qual equipe acumulou mais MVPs? Ter MVP se traduz em boa classificacao?

**Objetivo:** Verificar a relacao entre premios individuais e sucesso coletivo.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> mvp_equipes = df[df['MVP'] == 1.0].groupby('Equipe').agg(
>     total_mvps=('MVP', 'count'),
>     temporadas=('Temporada', lambda x: ', '.join(x))
> ).sort_values('total_mvps', ascending=False)
>
> mvp_class = (
>     df[df['MVP'] == 1.0][['Jogador', 'Equipe', 'Temporada']]
>     .merge(df_class, on=['Equipe', 'Temporada'])
> )
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT b."Jogador", b."Equipe", b."Temporada", c."Classificacao", c."AP(%)"
> FROM base_nbb b
> JOIN classificacao c ON b."Equipe" = c."Equipe" AND b."Temporada" = c."Temporada"
> WHERE b."MVP" = 1.0
> ORDER BY b."Temporada";
> ```

</details>

**Insight:** A concentracao de MVPs em certos clubes e sua posicao na tabela revelam se o premio individual esta associado ao sucesso coletivo.

---

### Pergunta 15: Indice de Dominancia - Quais os 10 melhores jogadores-temporada da historia do NBB?

**Objetivo:** Criar uma metrica propria usando z-scores de pontos, rebotes, assistencias e eficiencia por jogo, normalizados por temporada.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> d = df[df['JO_TOTAL'] >= 20].copy()
> for col in ['Pts_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO', 'EF_PORJOGO']:
>     media = d.groupby('Temporada')[col].transform('mean')
>     std = d.groupby('Temporada')[col].transform('std')
>     d[f'z_{col}'] = (d[col] - media) / std
>
> d['Indice_Dominancia'] = (
>     d['z_Pts_PORJOGO'] + d['z_RT_PORJOGO'] +
>     d['z_AS_PORJOGO'] + d['z_EF_PORJOGO']
> )
> top10 = d.nlargest(10, 'Indice_Dominancia')
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH stats AS (
>     SELECT *,
>         AVG("Pts_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_pts,
>         STDDEV("Pts_PORJOGO") OVER (PARTITION BY "Temporada") AS std_pts,
>         AVG("RT_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_reb,
>         STDDEV("RT_PORJOGO") OVER (PARTITION BY "Temporada") AS std_reb,
>         AVG("AS_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_ast,
>         STDDEV("AS_PORJOGO") OVER (PARTITION BY "Temporada") AS std_ast,
>         AVG("EF_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_ef,
>         STDDEV("EF_PORJOGO") OVER (PARTITION BY "Temporada") AS std_ef
>     FROM base_nbb WHERE "JO_TOTAL" >= 20
> )
> SELECT "Jogador", "Equipe", "Temporada",
>        ROUND((
>            ("Pts_PORJOGO" - avg_pts) / NULLIF(std_pts, 0) +
>            ("RT_PORJOGO" - avg_reb) / NULLIF(std_reb, 0) +
>            ("AS_PORJOGO" - avg_ast) / NULLIF(std_ast, 0) +
>            ("EF_PORJOGO" - avg_ef) / NULLIF(std_ef, 0)
>        )::numeric, 3) AS indice_dominancia
> FROM stats
> ORDER BY indice_dominancia DESC
> LIMIT 10;
> ```

</details>

**Insight:** O Indice de Dominancia permite comparacoes justas entre temporadas diferentes, revelando as performances individuais mais extraordinarias da historia do NBB.

---

## Estrutura do Projeto

```
analise_NBB/
  README.md                  # Este arquivo
  analise_nbb.ipynb          # Notebook com todas as analises
  dados_NBB.ipynb            # Coleta de dados via API do Kaggle
  .env                       # Chaves de API (nao versionado)
  .gitignore                 # Arquivos ignorados pelo Git
  Base_NBB.csv               # Dados dos jogadores
  Classificao.csv            # Classificacao dos times
  Descrio Variveis.csv       # Dicionario de variaveis
```

## Coleta de Dados (Kaggle API)

O arquivo **`dados_NBB.ipynb`** contem o algoritmo que acessa os dados diretamente pela **API do Kaggle**, sem necessidade de download manual. Os dados sao baixados para um diretorio temporario (`/tmp/nbb`) e carregados em memoria com Pandas — nenhum arquivo permanece salvo em disco.

Para utilizar, crie e configure sua chave de API no arquivo `.env`:

```
KAGGLE_API_TOKEN=seu_token_aqui
```

> O `.env` deve ser incluido no `.gitignore` para **nao ser enviado ao GitHub**, protegendo suas credenciais.

## Tecnologias Utilizadas

- **Python 3** (Pandas, NumPy, python-dotenv)
- **PostgreSQL** (queries equivalentes)
- **Jupyter Notebook**
- **Kaggle API** (coleta de dados)

## Como Executar

1. Clone o repositorio
2. Crie o arquivo `.env` na raiz e adicione seu token do Kaggle
3. Execute `dados_NBB.ipynb` para baixar os dados via API
4. Se preferir usar pela API configure `analise_nbb.ipynb` para isso. Se for baixar localmente acesse o dataset online, faça o download e coloque os arquivos na pasta do projeto.
5. Abra `analise_nbb.ipynb` e execute as celulas sequencialmente

---

> Projeto desenvolvido para analise exploratoria de dados esportivos do basquete brasileiro.
