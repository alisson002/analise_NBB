# Análise de Dados do NBB (Novo Basquete Brasil)

Análise exploratória dos dados históricos do **NBB** (Novo Basquete Brasil) abrangendo as temporadas de **2008-09 a 2021-22**. O projeto responde **15 perguntas analíticas** utilizando **Pandas** e **PostgreSQL**, gerando insights sobre jogadores, equipes e tendências da principal liga de basquete do Brasil.

---

## Sobre os Dados

| Arquivo | Descrição | Registros |
|---------|-----------|-----------|
| `Base_NBB.csv` | Estatísticas individuais dos jogadores por temporada | 3.201 registros, 70 colunas |
| `Classificao.csv` | Classificação final dos times por temporada | 219 registros |
| `Descrio Variveis.xlsx` | Dicionário das variáveis | 32 variáveis |

**Fonte:** [Kaggle - NBB Stats All Seasons](https://www.kaggle.com/datasets/gabrielpastorello/novo-basquete-brasil-nbb-stats-all-seasons)

> Na carga do notebook são removidas 6 linhas inválidas (`Jogador = '#'`) e 2 colunas duplicadas, resultando em **3.195 registros e 68 colunas** analisados.

### Principais variáveis

| Sigla | Significado |
|-------|-------------|
| PTS | Pontos |
| RT / RD / RO | Rebotes (total / defensivos / ofensivos) |
| AS | Assistências |
| BR | Bolas recuperadas |
| TO | Tocos |
| ER | Erros |
| EF | Eficiência |
| DD / TD | Duplos-duplos / Triplos-duplos |
| 2P% / 3P% / LL% | Aproveitamento de 2pts / 3pts / lances livres |
| JO | Número de partidas |
| MVP | Jogador mais valioso da temporada (0 ou 1) |

> Cada variável possui versão `_TOTAL` (acumulado na temporada) e `_PORJOGO` (média por jogo).

### Limitações conhecidas dos dados

- **`Jogador` não é identificador único** — registra apenas o primeiro nome/apelido. Nomes comuns (Alex, Diego, Jefferson...) comprovadamente agregam atletas distintos: aparecem por equipes diferentes na mesma temporada somando mais jogos do que o calendário permite. Rankings históricos por jogador (Perguntas 1, 5 e 12) trazem essa ressalva.
- **6 linhas inválidas** com `Jogador = '#'` (uma delas com `Equipe = '0'`) — removidas na carga.
- **Colunas duplicadas** `Pts_TOTAL`/`Pts_PORJOGO` são cópias idênticas de `PTS_TOTAL`/`PTS_PORJOGO` — descartadas na carga.
- O dicionário (`Descrio Variveis.xlsx`) usa as siglas `EM`, `MIN` e `T/F`, enquanto a base usa `EN`, `Min` e `T/FC`.

> As queries PostgreSQL assumem as tabelas `base_nbb` e `classificacao` carregadas a partir dos dados **já limpos**, preservando os nomes originais das colunas (por isso o uso de aspas duplas em identificadores como `"3P%_PORJOGO"` e `"Classificação"`).

---

## 15 Perguntas e Respostas

Cada pergunta é respondida com duas abordagens: **Pandas** (Python) e **PostgreSQL**.

---

### Pergunta 1: Quais são os 10 jogadores com maior total de pontos acumulados em todas as temporadas do NBB?

**Objetivo:** Identificar os maiores pontuadores históricos da liga.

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
> top_pontuadores.index = range(1, 11)
> top_pontuadores
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT
>     "Jogador",
>     SUM("PTS_TOTAL") AS pontos_acumulados
> FROM base_nbb
> GROUP BY "Jogador"
> ORDER BY pontos_acumulados DESC
> LIMIT 10;
> ```

</details>

**Insight:** Os maiores acumuladores de pontos da história do NBB são **Alex (8.635 pts)**, **Jefferson (6.838)** e **Shamell (6.805)** — combinação de longevidade com alto volume ofensivo.

> **Ressalva importante:** como `Jogador` registra apenas o primeiro nome, os nomes *Alex*, *Jefferson*, *Arthur* e *Mineiro* comprovadamente agregam **mais de um atleta** (aparecem por equipes diferentes na mesma temporada, somando mais jogos do que o calendário permite). Este ranking deve ser lido como "pontos acumulados por nome" — a base não possui identificador único de jogador.

---
### Pergunta 2: Qual jogador registrou o maior número de duplos-duplos em uma única temporada? E de triplos-duplos?

**Objetivo:** Encontrar os jogadores mais versáteis da história da liga.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> # Recorde de duplos-duplos em uma temporada (retorna todos os empatados no recorde)
> max_dd = df[df['DD_TOTAL'] == df['DD_TOTAL'].max()][['Jogador', 'Equipe', 'Temporada', 'DD_TOTAL']]
> print('=== RECORDE DE DUPLOS-DUPLOS EM UMA TEMPORADA ===')
> print(max_dd.to_string(index=False))
>
> # Recorde de triplos-duplos em uma temporada (retorna todos os empatados no recorde)
> max_td = df[df['TD_TOTAL'] == df['TD_TOTAL'].max()][['Jogador', 'Equipe', 'Temporada', 'TD_TOTAL']]
> print('\n=== RECORDE DE TRIPLOS-DUPLOS EM UMA TEMPORADA ===')
> print(max_td.to_string(index=False))
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> -- Recorde de duplos-duplos (retorna todos os empatados no recorde)
> SELECT "Jogador", "Equipe", "Temporada", "DD_TOTAL"
> FROM base_nbb
> WHERE "DD_TOTAL" = (SELECT MAX("DD_TOTAL") FROM base_nbb);
>
> -- Recorde de triplos-duplos (retorna todos os empatados no recorde)
> SELECT "Jogador", "Equipe", "Temporada", "TD_TOTAL"
> FROM base_nbb
> WHERE "TD_TOTAL" = (SELECT MAX("TD_TOTAL") FROM base_nbb);
> ```

</details>

**Insight:** O recorde de duplos-duplos em uma temporada pertence a **Jefferson (São José, 2013-14)**, com **16 duplos-duplos**. Já o recorde de triplos-duplos, de **5**, foi alcançado **duas vezes pelo mesmo Georginho (São Paulo)** — nas temporadas **2019-20** e **2020-21** — jogadores completos, capazes de impactar pontos, rebotes e assistências na mesma partida.

---
### Pergunta 3: Quais são os 5 jogadores com maior média de assistências por jogo, considerando apenas temporadas com no mínimo 20 jogos?

**Objetivo:** Revelar os verdadeiros armadores da liga, com filtro para evitar distorções de amostras pequenas.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> top_assistentes = (
>     df[df['JO_TOTAL'] >= 20]
>     .nlargest(5, 'AS_PORJOGO')
>     [['Jogador', 'Equipe', 'Temporada', 'AS_PORJOGO', 'JO_TOTAL']]
>     .reset_index(drop=True)
> )
> top_assistentes.index = range(1, 6)
> top_assistentes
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

**Insight:** O líder histórico é **Sucatzky (123 Minas, 2009-10)**, com **8,96 assistências por jogo** — patamar de elite para criação de jogo. O filtro de 20 jogos garante que as médias refletem produção sustentada ao longo da temporada, e não amostras pequenas.

---
### Pergunta 4: Como evoluiu a média de arremessos de 3 pontos tentados e o aproveitamento de 3 pontos ao longo das temporadas?

**Objetivo:** Verificar se o NBB seguiu a tendência global de aumento no volume de bolas de três.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> filtro = df[df['JO_TOTAL'] >= 10]
> evolucao_3p = (
>     filtro.groupby('Temporada')
>     .agg(
>         media_3pt_tentados=('3PT_PORJOGO', 'mean'),
>         media_aproveitamento_3p=('3P%_PORJOGO', 'mean')
>     )
>     .round(2)
> )
> evolucao_3p
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT
>     "Temporada",
>     ROUND(AVG("3PT_PORJOGO")::numeric, 2) AS media_3pt_tentados,
>     ROUND(AVG("3P%_PORJOGO")::numeric, 2) AS media_aproveitamento_3p
> FROM base_nbb
> WHERE "JO_TOTAL" >= 10
> GROUP BY "Temporada"
> ORDER BY "Temporada";
> ```

</details>

**Insight:** O volume de arremessos de 3 pontos tentados por jogador cresceu de **2,40/jogo (2008-09)** para **2,81/jogo (2021-22)** — alta de **17%**, com pico justamente na última temporada. O NBB acompanhou a tendência global de valorização da bola de três. O aproveitamento, porém, permaneceu estável em torno de **28%**: arremessa-se mais, sem ganho de precisão.

---
### Pergunta 5: Quantos jogadores foram eleitos MVP em mais de uma temporada? Quais são e quais suas médias?

**Objetivo:** Identificar a elite absoluta do NBB.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> mvps = df[df['MVP'] == 1.0]
> mvp_multi = (
>     mvps.groupby('Jogador')
>     .agg(
>         total_mvps=('MVP', 'count'),
>         temporadas=('Temporada', lambda x: ', '.join(sorted(x))),
>         media_pts=('PTS_PORJOGO', 'mean'),
>         media_reb=('RT_PORJOGO', 'mean'),
>         media_ast=('AS_PORJOGO', 'mean')
>     )
>     .query('total_mvps > 1')
>     .sort_values('total_mvps', ascending=False)
>     .round(2)
> )
> print(f'Jogadores com mais de 1 MVP: {len(mvp_multi)}')
> mvp_multi
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT
>     "Jogador",
>     COUNT(*) AS total_mvps,
>     STRING_AGG("Temporada", ', ' ORDER BY "Temporada") AS temporadas,
>     ROUND(AVG("PTS_PORJOGO")::numeric, 2) AS media_pts,
>     ROUND(AVG("RT_PORJOGO")::numeric, 2) AS media_reb,
>     ROUND(AVG("AS_PORJOGO")::numeric, 2) AS media_ast
> FROM base_nbb
> WHERE "MVP" = 1.0
> GROUP BY "Jogador"
> HAVING COUNT(*) > 1
> ORDER BY total_mvps DESC;
> ```

</details>

**Insight:** Apenas **2 jogadores** conquistaram mais de um MVP: **Marquinhos (3 prêmios** — 2012-13, 2015-16 e 2017-18, todos pelo Flamengo, com médias de **18,3 pts** e **4,1 rebotes** nas temporadas premiadas**)** e **Marcelinho (2 prêmios** — 2008-09 e 2009-10, com médias de **26,8 pts**, **6,2 rebotes** e **3,1 assistências)**. Como as médias usam apenas as linhas premiadas e nenhum dos dois nomes possui homônimo na mesma temporada, esta análise não é afetada pela limitação de nomes da base.

---
### Pergunta 6: Qual a correlação entre eficiência por jogo e pontos por jogo?

**Objetivo:** Explorar se eficiência se resume a pontuação ou se existem jogadores de "impacto silencioso".

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> filtro_jogos = df[df['JO_TOTAL'] >= 15].copy()
> correlacao = filtro_jogos['EF_PORJOGO'].corr(filtro_jogos['PTS_PORJOGO'])
> print(f'Correlação Pearson entre EF_PORJOGO e PTS_PORJOGO: {correlacao:.4f}')
>
> # Jogadores com alta eficiência mas baixa pontuação ("impacto silencioso")
> mediana_ef = filtro_jogos['EF_PORJOGO'].median()
> mediana_pts = filtro_jogos['PTS_PORJOGO'].median()
>
> silenciosos = (
>     filtro_jogos[(filtro_jogos['EF_PORJOGO'] > mediana_ef * 1.5) & (filtro_jogos['PTS_PORJOGO'] < mediana_pts)]
>     .nlargest(5, 'EF_PORJOGO')
>     [['Jogador', 'Equipe', 'Temporada', 'EF_PORJOGO', 'PTS_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO']]
> )
> print(f'\nJogadores de "impacto silencioso" (alta eficiência, baixa pontuação):')
> silenciosos
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> -- Correlação (PostgreSQL nativo)
> SELECT CORR("EF_PORJOGO", "PTS_PORJOGO") AS correlacao
> FROM base_nbb
> WHERE "JO_TOTAL" >= 15;
>
> -- Jogadores de impacto silencioso
> WITH medianas AS (
>     SELECT
>         PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY "EF_PORJOGO") AS med_ef,
>         PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY "PTS_PORJOGO") AS med_pts
>     FROM base_nbb WHERE "JO_TOTAL" >= 15
> )
> SELECT b."Jogador", b."Equipe", b."Temporada",
>        b."EF_PORJOGO", b."PTS_PORJOGO", b."RT_PORJOGO", b."AS_PORJOGO"
> FROM base_nbb b, medianas m
> WHERE b."JO_TOTAL" >= 15
>   AND b."EF_PORJOGO" > m.med_ef * 1.5
>   AND b."PTS_PORJOGO" < m.med_pts
> ORDER BY b."EF_PORJOGO" DESC
> LIMIT 5;
> ```

</details>

**Insight:** A correlação de Pearson entre eficiência e pontos por jogo é **0.9179** — pontuação é, de longe, o principal componente da eficiência. Ainda assim, **8 jogadores-temporada** combinam eficiência 50% acima da mediana com pontuação abaixo dela; o caso extremo é **Teichmann (2020-21)**, com **EF de 16,4** marcando apenas **6,5 pts/jogo** — impacto gerado por rebotes, assistências e defesa.

---
### Pergunta 7: Quais jogadores tiveram a melhor relação entre bolas recuperadas e erros (BR/ER)?

**Objetivo:** Medir a "limpeza" defensiva dos jogadores.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> df_bre = df[(df['JO_TOTAL'] >= 15) & (df['ER_TOTAL'] > 0)].copy()
> df_bre['BR_ER_ratio'] = (df_bre['BR_TOTAL'] / df_bre['ER_TOTAL']).round(2)
>
> top_br_er = (
>     df_bre.sort_values(['BR_ER_ratio', 'BR_TOTAL', 'Jogador'], ascending=[False, False, True]).head(10)
>     [['Jogador', 'Equipe', 'Temporada', 'BR_TOTAL', 'ER_TOTAL', 'BR_ER_ratio', 'JO_TOTAL']]
>     .reset_index(drop=True)
> )
> top_br_er.index = range(1, 11)
> top_br_er
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador", "Equipe", "Temporada",
>        "BR_TOTAL", "ER_TOTAL",
>        ROUND(("BR_TOTAL"::numeric / "ER_TOTAL"), 2) AS br_er_ratio,
>        "JO_TOTAL"
> FROM base_nbb
> WHERE "JO_TOTAL" >= 15 AND "ER_TOTAL" > 0
> ORDER BY br_er_ratio DESC, "BR_TOTAL" DESC, "Jogador"
> LIMIT 10;
> ```

</details>

**Insight:** Com critério de desempate por volume (razão, depois total de bolas recuperadas), o topo do ranking é de **Alexandrino (UNIFACISA, 2021-22)**, com razão **3,0** (3 bolas recuperadas / 1 erro). Vale notar que a métrica favorece volumes baixos: o corte do top-10 é **2,00**, enquanto a mediana da liga é **0,53** — ou seja, a maioria dos jogadores comete mais erros do que recupera bolas, e razões acima de 1 já indicam defensores que criam turnovers sem comprometer a posse.

---
### Pergunta 8: Os times campeões possuíam o jogador mais eficiente daquela temporada?

**Objetivo:** Testar se desempenho individual excepcional se traduz em títulos.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> # Jogador mais eficiente por temporada
> mais_eficiente = (
>     df[df['JO_TOTAL'] >= 15]
>     .loc[df[df['JO_TOTAL'] >= 15].groupby('Temporada')['EF_PORJOGO'].idxmax()]
>     [['Jogador', 'Equipe', 'Temporada', 'EF_PORJOGO']]
> )
>
> # Time campeão por temporada
> campeoes = df_class[df_class['Classificação'] == 1][['Equipe', 'Temporada']].rename(columns={'Equipe': 'Equipe_Campeã'})
>
> # Comparação
> comp = mais_eficiente.merge(campeoes, on='Temporada', how='left')
> comp['No_Campeao'] = comp['Equipe'] == comp['Equipe_Campeã']
> comp = comp.reset_index(drop=True)
> print(f"O jogador mais eficiente estava no campeão em {comp['No_Campeao'].sum()} de {len(comp)} temporadas")
> comp
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH mais_eficiente AS (
>     SELECT DISTINCT ON ("Temporada")
>         "Jogador", "Equipe", "Temporada", "EF_PORJOGO"
>     FROM base_nbb
>     WHERE "JO_TOTAL" >= 15
>     ORDER BY "Temporada", "EF_PORJOGO" DESC
> ),
> campeoes AS (
>     SELECT "Equipe" AS equipe_campea, "Temporada"
>     FROM classificacao
>     WHERE "Classificação" = 1
> )
> SELECT me.*, c.equipe_campea,
>        (me."Equipe" = c.equipe_campea) AS no_campeao
> FROM mais_eficiente me
> LEFT JOIN campeoes c ON me."Temporada" = c."Temporada"
> ORDER BY me."Temporada";
> ```

</details>

**Insight:** Em apenas **4 de 14 temporadas** o jogador mais eficiente (EF por jogo, mínimo de 15 jogos) estava no time campeão. Na maioria dos anos o título foi para equipes que não tinham o líder individual de eficiência — reforço de que o basquete é fundamentalmente **coletivo**: um grande destaque individual não garante troféu.

---
### Pergunta 9: Qual a correlação entre a média de pontos por jogo dos jogadores de um time e o aproveitamento (AP%) do time?

**Objetivo:** Medir se times com jogadores que marcam mais individualmente vencem mais.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> media_time = (
>     df[df['JO_TOTAL'] >= 10]
>     .groupby(['Equipe', 'Temporada'])['PTS_PORJOGO']
>     .mean()
>     .reset_index()
>     .rename(columns={'PTS_PORJOGO': 'Media_Pts_Time'})
> )
>
> merge = media_time.merge(df_class, on=['Equipe', 'Temporada'], how='inner')
> corr = merge['Media_Pts_Time'].corr(merge['AP(%)'])
> print(f'Correlação entre média de pontos do elenco e AP(%): {corr:.4f}')
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH media_time AS (
>     SELECT "Equipe", "Temporada",
>            AVG("PTS_PORJOGO") AS media_pts_time
>     FROM base_nbb
>     WHERE "JO_TOTAL" >= 10
>     GROUP BY "Equipe", "Temporada"
> )
> SELECT CORR(mt.media_pts_time, c."AP(%)") AS correlacao
> FROM media_time mt
> JOIN classificacao c ON mt."Equipe" = c."Equipe" AND mt."Temporada" = c."Temporada";
> ```

</details>

**Insight:** A correlação entre a média de pontos por jogo do elenco e o aproveitamento do time é **0.5008** — positiva e moderada. Elencos que pontuam mais individualmente tendem a vencer mais, mas cerca de metade da variação do aproveitamento **não** é explicada pelo ataque individual, sobrando espaço relevante para defesa, ritmo coletivo e profundidade de elenco.

---
### Pergunta 10: Times entre os 4 primeiros possuem mais bolas recuperadas? A defesa ativa é diferencial?

**Objetivo:** Verificar se a pressão defensiva é um diferencial mensurável entre os melhores times.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> br_por_time = (
>     df.groupby(['Equipe', 'Temporada'])['BR_TOTAL']
>     .sum()
>     .reset_index()
>     .rename(columns={'BR_TOTAL': 'BR_Total_Equipe'})
> )
>
> merge_br = br_por_time.merge(df_class, on=['Equipe', 'Temporada'], how='inner')
> merge_br['Top4'] = merge_br['Classificação'] <= 4
>
> comparacao = merge_br.groupby('Top4')['BR_Total_Equipe'].mean().round(2)
> print('Média de bolas recuperadas por equipe:')
> print(f'  Top 4:        {comparacao[True]}')
> print(f'  Demais times: {comparacao[False]}')
> print(f'  Diferença:    {(comparacao[True] - comparacao[False]):.2f} ({((comparacao[True]/comparacao[False]-1)*100):.1f}% a mais)')
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH br_equipe AS (
>     SELECT "Equipe", "Temporada", SUM("BR_TOTAL") AS br_total_equipe
>     FROM base_nbb
>     GROUP BY "Equipe", "Temporada"
> )
> SELECT
>     CASE WHEN c."Classificação" <= 4 THEN 'Top 4' ELSE 'Demais' END AS grupo,
>     ROUND(AVG(b.br_total_equipe)::numeric, 2) AS media_br
> FROM br_equipe b
> JOIN classificacao c ON b."Equipe" = c."Equipe" AND b."Temporada" = c."Temporada"
> GROUP BY grupo;
> ```

</details>

**Insight:** O resultado **contraria a hipótese**: times do top-4 somam em média **204,14 bolas recuperadas** por temporada, contra **207,20** dos demais — **1,5% a menos**. Roubo de bola, isoladamente, não distingue os melhores times do NBB; o diferencial competitivo dos líderes deve estar em outros fatores (eficiência ofensiva, rebote, defesa posicional).

---
### Pergunta 11: Quais jogadores estão no top-10 de pontos e assistências por jogo na mesma temporada?

**Objetivo:** Identificar os jogadores mais completos ofensivamente.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> filtro20 = df[df['JO_TOTAL'] >= 20].copy()
> filtro20['rank_pts'] = filtro20.groupby('Temporada')['PTS_PORJOGO'].rank(ascending=False, method='min')
> filtro20['rank_ast'] = filtro20.groupby('Temporada')['AS_PORJOGO'].rank(ascending=False, method='min')
>
> duplo_top10 = (
>     filtro20[(filtro20['rank_pts'] <= 10) & (filtro20['rank_ast'] <= 10)]
>     [['Jogador', 'Equipe', 'Temporada', 'PTS_PORJOGO', 'AS_PORJOGO', 'rank_pts', 'rank_ast']]
>     .sort_values('Temporada')
>     .reset_index(drop=True)
> )
> print(f'Total de ocorrências: {len(duplo_top10)}')
> duplo_top10
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH ranked AS (
>     SELECT *,
>         RANK() OVER (PARTITION BY "Temporada" ORDER BY "PTS_PORJOGO" DESC) AS rank_pts,
>         RANK() OVER (PARTITION BY "Temporada" ORDER BY "AS_PORJOGO" DESC) AS rank_ast
>     FROM base_nbb
>     WHERE "JO_TOTAL" >= 20
> )
> SELECT "Jogador", "Equipe", "Temporada",
>        "PTS_PORJOGO", "AS_PORJOGO", rank_pts, rank_ast
> FROM ranked
> WHERE rank_pts <= 10 AND rank_ast <= 10
> ORDER BY "Temporada";
> ```

</details>

**Insight:** Foram **16 ocorrências** de jogadores simultaneamente no top-10 de pontos **e** de assistências da mesma temporada (mínimo de 20 jogos). **Georginho** e **Nezinho** aparecem **2 vezes cada** — os motores ofensivos mais completos da liga, capazes de pontuar em alto nível e ainda criar para os companheiros.

---
### Pergunta 12: Qual jogador teve a maior consistência (menor desvio padrão) de pontos por jogo entre temporadas?

**Objetivo:** Encontrar jogadores confiáveis ao longo de múltiplas temporadas (menor desvio padrão).

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> consistencia = (
>     df[df['JO_TOTAL'] >= 15]
>     .groupby('Jogador')
>     .agg(
>         temporadas=('Temporada', 'count'),
>         media_pts=('PTS_PORJOGO', 'mean'),
>         desvio_pts=('PTS_PORJOGO', 'std')
>     )
>     .query('temporadas >= 4 and media_pts >= 5')
>     .reset_index()
>     .sort_values(['desvio_pts', 'Jogador'])
>     .round(2)
>     .head(10)
> )
> print('Top 10 jogadores mais CONSISTENTES (menor desvio padrão):')
> consistencia
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> SELECT "Jogador",
>        COUNT(*) AS temporadas,
>        ROUND(AVG("PTS_PORJOGO")::numeric, 2) AS media_pts,
>        ROUND(STDDEV("PTS_PORJOGO")::numeric, 2) AS desvio_pts
> FROM base_nbb
> WHERE "JO_TOTAL" >= 15
> GROUP BY "Jogador"
> HAVING COUNT(*) >= 4 AND AVG("PTS_PORJOGO") >= 5
> ORDER BY STDDEV("PTS_PORJOGO") ASC, "Jogador"
> LIMIT 10;
> ```

</details>

**Insight:** O jogador mais consistente é **Laws**: em **4 temporadas**, média de **10,18 pts/jogo** com desvio padrão de apenas **0,66**. Na sequência vêm **Tischer** (desvio 0,76 em 6 temporadas) e **Cipriano** (1,11 em 6). Vale a ressalva dos homônimos: nomes muito comuns podem somar temporadas de atletas distintos.

---
### Pergunta 13: Existe uma "idade de ouro" do NBB? Qual temporada teve o nível técnico mais elevado?

**Objetivo:** Criar um índice composto para avaliar a qualidade da liga ao longo do tempo.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> filtro_tecnico = df[df['JO_TOTAL'] >= 15]
> nivel_tecnico = (
>     filtro_tecnico.groupby('Temporada')
>     .agg(
>         media_ef=('EF_PORJOGO', 'mean'),
>         media_pts=('PTS_PORJOGO', 'mean'),
>         media_2p_pct=('2P%_PORJOGO', 'mean'),
>         media_3p_pct=('3P%_PORJOGO', 'mean'),
>         total_jogadores=('Jogador', 'count')
>     )
> )
> # Normalizar (min-max) e criar índice composto — sem arredondar antes, para casar com a query SQL
> for col in ['media_ef', 'media_pts', 'media_2p_pct', 'media_3p_pct']:
>     nivel_tecnico[f'{col}_norm'] = (nivel_tecnico[col] - nivel_tecnico[col].min()) / (nivel_tecnico[col].max() - nivel_tecnico[col].min())
>
> nivel_tecnico['indice_qualidade'] = (
>     nivel_tecnico['media_ef_norm'] + nivel_tecnico['media_pts_norm'] +
>     nivel_tecnico['media_2p_pct_norm'] + nivel_tecnico['media_3p_pct_norm']
> ).round(3)
>
> resultado = (
>     nivel_tecnico[['media_ef', 'media_pts', 'media_2p_pct', 'media_3p_pct', 'indice_qualidade']]
>     .round({'media_ef': 2, 'media_pts': 2, 'media_2p_pct': 2, 'media_3p_pct': 2})
>     .sort_values('indice_qualidade', ascending=False)
> )
> print('Ranking de temporadas por nível técnico:')
> resultado
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH stats AS (
>     SELECT "Temporada",
>            AVG("EF_PORJOGO") AS media_ef,
>            AVG("PTS_PORJOGO") AS media_pts,
>            AVG("2P%_PORJOGO") AS media_2p,
>            AVG("3P%_PORJOGO") AS media_3p
>     FROM base_nbb
>     WHERE "JO_TOTAL" >= 15
>     GROUP BY "Temporada"
> ),
> min_max AS (
>     SELECT MIN(media_ef) AS min_ef, MAX(media_ef) AS max_ef,
>            MIN(media_pts) AS min_pts, MAX(media_pts) AS max_pts,
>            MIN(media_2p) AS min_2p, MAX(media_2p) AS max_2p,
>            MIN(media_3p) AS min_3p, MAX(media_3p) AS max_3p
>     FROM stats
> )
> SELECT s."Temporada",
>        ROUND(s.media_ef::numeric, 2) AS media_ef,
>        ROUND(s.media_pts::numeric, 2) AS media_pts,
>        ROUND((
>            (s.media_ef - mm.min_ef) / NULLIF(mm.max_ef - mm.min_ef, 0) +
>            (s.media_pts - mm.min_pts) / NULLIF(mm.max_pts - mm.min_pts, 0) +
>            (s.media_2p - mm.min_2p) / NULLIF(mm.max_2p - mm.min_2p, 0) +
>            (s.media_3p - mm.min_3p) / NULLIF(mm.max_3p - mm.min_3p, 0)
>        )::numeric, 3) AS indice_qualidade
> FROM stats s, min_max mm
> ORDER BY indice_qualidade DESC;
> ```

</details>

**Insight:** A "idade de ouro" técnica do NBB aponta para **2009-10**, com índice composto de **3,640** (máximo teórico = 4), seguida por **2010-11 (2,868)**. As temporadas iniciais registraram os melhores aproveitamentos e eficiência média — em parte reflexo do jogo mais interior da época (mais arremessos de 2 pontos, de conversão mais alta).

---
### Pergunta 14: Qual equipe acumulou mais MVPs? Existe relação entre ter MVP e a classificação final?

**Objetivo:** Verificar a relação entre prêmios individuais e sucesso coletivo.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> mvp_equipes = (
>     df[df['MVP'] == 1.0]
>     .groupby('Equipe')
>     .agg(total_mvps=('MVP', 'count'), temporadas_mvp=('Temporada', lambda x: ', '.join(sorted(x))))
>     .sort_values('total_mvps', ascending=False)
> )
> print('MVPs por equipe:')
> print(mvp_equipes)
>
> # Classificação dos times nos anos em que tiveram MVP
> mvp_class = (
>     df[df['MVP'] == 1.0][['Jogador', 'Equipe', 'Temporada']]
>     .merge(df_class, on=['Equipe', 'Temporada'], how='left')
>     [['Jogador', 'Equipe', 'Temporada', 'Classificação', 'AP(%)']]
> )
> print(f'\nClassificação média do time do MVP: {mvp_class["Classificação"].mean():.1f}º lugar')
> mvp_class
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> -- MVPs por equipe
> SELECT "Equipe", COUNT(*) AS total_mvps,
>        STRING_AGG("Temporada", ', ' ORDER BY "Temporada") AS temporadas
> FROM base_nbb
> WHERE "MVP" = 1.0
> GROUP BY "Equipe"
> ORDER BY total_mvps DESC;
>
> -- Classificação do time do MVP
> SELECT b."Jogador", b."Equipe", b."Temporada",
>        c."Classificação", c."AP(%)"
> FROM base_nbb b
> JOIN classificacao c ON b."Equipe" = c."Equipe" AND b."Temporada" = c."Temporada"
> WHERE b."MVP" = 1.0
> ORDER BY b."Temporada";
> ```

</details>

**Insight:** O **Flamengo** lidera com **5 MVPs**, seguido pelo **São Paulo com 3**. O prêmio anda junto do sucesso coletivo: a classificação média do time do MVP é **2,6º lugar**, e em **6 das 14 temporadas** o MVP jogava no 1º colocado da fase de classificação — MVPs raramente saem de times medianos.

---
### Pergunta 15: Índice de Dominância — Quais os 10 melhores jogadores-temporada da história do NBB?

**Objetivo:** Criar uma métrica própria usando z-scores de pontos, rebotes, assistências e eficiência por jogo, normalizados por temporada.

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white"><img src="https://img.shields.io/badge/Pandas-Python-3776AB?style=flat&logo=python&logoColor=white" alt="Python"></picture> &nbsp;<b>Pandas</b></summary>

<br>

> ```python
> df_dom = df[df['JO_TOTAL'] >= 20].copy()
>
> for col in ['PTS_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO', 'EF_PORJOGO']:
>     media = df_dom.groupby('Temporada')[col].transform('mean')
>     std = df_dom.groupby('Temporada')[col].transform('std')
>     df_dom[f'z_{col}'] = (df_dom[col] - media) / std
>
> df_dom['Indice_Dominancia'] = (
>     df_dom['z_PTS_PORJOGO'] + df_dom['z_RT_PORJOGO'] +
>     df_dom['z_AS_PORJOGO'] + df_dom['z_EF_PORJOGO']
> ).round(3)
>
> top_dominancia = (
>     df_dom.sort_values(['Indice_Dominancia', 'Jogador', 'Temporada'], ascending=[False, True, True]).head(10)
>     [['Jogador', 'Equipe', 'Temporada', 'PTS_PORJOGO', 'RT_PORJOGO', 'AS_PORJOGO', 'EF_PORJOGO', 'Indice_Dominancia']]
>     .reset_index(drop=True)
> )
> top_dominancia.index = range(1, 11)
> top_dominancia
> ```

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-SQL-4169E1?style=flat&logo=postgresql&logoColor=white" alt="SQL"></picture> &nbsp;<b>PostgreSQL</b></summary>

<br>

> ```sql
> WITH stats AS (
>     SELECT *,
>         AVG("PTS_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_pts,
>         STDDEV("PTS_PORJOGO") OVER (PARTITION BY "Temporada") AS std_pts,
>         AVG("RT_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_reb,
>         STDDEV("RT_PORJOGO") OVER (PARTITION BY "Temporada") AS std_reb,
>         AVG("AS_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_ast,
>         STDDEV("AS_PORJOGO") OVER (PARTITION BY "Temporada") AS std_ast,
>         AVG("EF_PORJOGO") OVER (PARTITION BY "Temporada") AS avg_ef,
>         STDDEV("EF_PORJOGO") OVER (PARTITION BY "Temporada") AS std_ef
>     FROM base_nbb
>     WHERE "JO_TOTAL" >= 20
> )
> SELECT "Jogador", "Equipe", "Temporada",
>        "PTS_PORJOGO", "RT_PORJOGO", "AS_PORJOGO", "EF_PORJOGO",
>        ROUND((
>            ("PTS_PORJOGO" - avg_pts) / NULLIF(std_pts, 0) +
>            ("RT_PORJOGO" - avg_reb) / NULLIF(std_reb, 0) +
>            ("AS_PORJOGO" - avg_ast) / NULLIF(std_ast, 0) +
>            ("EF_PORJOGO" - avg_ef) / NULLIF(std_ef, 0)
>        )::numeric, 3) AS indice_dominancia
> FROM stats
> ORDER BY indice_dominancia DESC, "Jogador", "Temporada"
> LIMIT 10;
> ```

</details>

**Insight:** O Índice de Dominância revela um domínio recente impressionante: **Georginho ocupa as três primeiras posições da história** — **10,70 (Sesi Franca, 2021-22)**, **10,52 (São Paulo, 2019-20)** e **10,43 (São Paulo, 2020-21)** — desempenho de pontos, rebotes, assistências e eficiência muito acima dos contemporâneos, normalizado por temporada. Não por acaso, foi MVP em 2019-20.

---

## Conclusão

Esta análise cobriu 15 perguntas que exploram diferentes dimensões dos dados do NBB:

| Tema | Perguntas | Principal Descoberta |
|------|-----------|----------------------|
| Pontuação / Cestinhas | 1, 11, 15 | Georginho domina o Índice de Dominância (top-3 histórico); ranking all-time por nome exige ressalva de homônimos |
| MVP e Elite | 2, 5, 14 | Só Marquinhos (3) e Marcelinho (2) repetiram MVP; Flamengo lidera com 5 prêmios |
| Eficiência e Métricas Avançadas | 6, 7, 15 | Correlação EF×PTS = 0.92; há jogadores de "impacto silencioso" (alta EF, poucos pontos) |
| Defesa | 7, 10 | Top-4 **não** recupera mais bolas (1,5% a menos) — roubos não separam os melhores |
| Assistências e Versatilidade | 3, 11 | Sucatzky detém o recorde (8,96 asts/jogo); 16 ocorrências de duplo top-10 |
| Tendências Históricas | 4, 13 | Volume de 3PT cresceu 17% sem ganho de aproveitamento; melhor nível técnico em 2009-10 |
| Consistência | 12 | Laws: desvio de apenas 0,66 pts em 4 temporadas |
| Correlação Jogador-Time | 8, 9, 10, 14 | Estrela individual raramente garante título (4/14); ataque explica ~50% do aproveitamento |

> **Insight geral:** o NBB premia o coletivo — o jogador mais eficiente quase nunca está no campeão e o ataque individual explica só metade do sucesso dos times. O jogo de 3 pontos cresceu sem ganho de precisão, e a era recente tem em **Georginho** seu jogador mais dominante. A base possui limitações (nomes não únicos, sem ID de jogador) que pedem cautela em rankings históricos por atleta.

---

## Estrutura do Projeto

```
analise_NBB/
├── README.md                  # Este arquivo
├── analise_nbb.ipynb          # Notebook com as 15 análises (Pandas + SQL)
├── dados_NBB.ipynb            # Coleta de dados via API do Kaggle
├── dashboard_streamlit.py     # Dashboard interativo (Streamlit + Plotly)
├── index.html                 # Dashboard estático (Chart.js) — GitHub Pages
├── dashboard.html             # Cópia do index.html (mesmo dashboard)
├── requirements.txt           # Dependências Python
├── .gitignore                 # Ignora .env, /tmp, caches
├── .env                       # Credenciais Kaggle (criado por você, não versionado)
├── Base_NBB.csv               # Estatísticas dos jogadores
├── Classificao.csv            # Classificação dos times
└── Descrio Variveis.xlsx      # Dicionário de variáveis
```

## Coleta de Dados (Kaggle API)

O arquivo **`dados_NBB.ipynb`** baixa os dados diretamente pela **API do Kaggle** para um diretório temporário (`/tmp/nbb`), fora da pasta do projeto, e os carrega em DataFrames com Pandas.

Autenticação (uma das opções):

1. Crie um arquivo `.env` na raiz com o token gerado em *Kaggle → Settings → API → Generate New Token* (suportado pela biblioteca `kaggle` >= 2.x):

   ```
   KAGGLE_API_TOKEN=seu_token_aqui
   ```

2. Ou salve o `kaggle.json` clássico em `~/.kaggle/kaggle.json`.

> O `.env` está no `.gitignore` para **não ser enviado ao GitHub**, protegendo suas credenciais.

## Dashboards

- **`dashboard_streamlit.py`** — dashboard interativo em Streamlit + Plotly: `streamlit run dashboard_streamlit.py`
- **`index.html` / `dashboard.html`** — dashboard estático (Chart.js + PapaParse) que lê os CSVs direto no navegador. Sirva a pasta por HTTP: `python -m http.server 8000` e acesse `http://localhost:8000/`.

## Tecnologias Utilizadas

- **Python 3** (Pandas, NumPy, python-dotenv)
- **PostgreSQL** (queries equivalentes, documentadas)
- **Jupyter Notebook**
- **Kaggle API** (coleta de dados)
- **Streamlit + Plotly** e **Chart.js** (dashboards)

## Como Executar

1. Clone o repositório
2. Instale as dependências: `pip install -r requirements.txt`
3. *(Opcional)* Configure a autenticação do Kaggle (`.env` com `KAGGLE_API_TOKEN` ou `~/.kaggle/kaggle.json`) e execute `dados_NBB.ipynb` para baixar os dados via API
4. Abra `analise_nbb.ipynb` e execute as células em ordem — a **Opção 2 (carregamento local)** funciona sem Kaggle, usando os CSVs já presentes na pasta
5. Para os dashboards: `streamlit run dashboard_streamlit.py` ou `python -m http.server 8000` → `http://localhost:8000/`

---

> Projeto desenvolvido para análise exploratória de dados esportivos do basquete brasileiro.
