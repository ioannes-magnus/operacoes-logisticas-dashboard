# Resultados das consultas SQL

> Dados 100% sintéticos, gerados em Python para este portfólio. Banco SQLite `sql/operacoes.db`, consultas em `sql/consultas.sql`, executadas de verdade para gerar este arquivo.

## Consulta 1 — Visão geral: total de movimentações e valor movimentado

| total_movimentacoes | quantidade_total_itens | valor_total_movimentado | ticket_medio |
|---|---|---|---|
| 1800 | 23354 | 27475894.75 | 15264.39 |

## Consulta 2 — Filtro + agregação: valor e quantidade por centro de distribuição

| centro_distribuicao | movimentacoes | itens | valor_total |
|---|---|---|---|
| Brasília | 503 | 6304 | 7860634.68 |
| Goiânia | 387 | 5041 | 5031698.52 |
| Anápolis | 264 | 3336 | 4566459.87 |
| Uberlândia | 225 | 3055 | 3602041.59 |
| Palmas | 167 | 2209 | 2161025.24 |

## Consulta 3 — JOIN com a dimensão de centros: desempenho por região

| regiao | movimentacoes | valor_total |
|---|---|---|
| Centro-Oeste | 1333 | 20544820.87 |
| Sudeste | 270 | 4293371.98 |
| Norte | 197 | 2637701.9 |

## Consulta 4 — Taxa de atraso por centro (só movimentações concluídas)

| centro_distribuicao | concluidas | com_atraso | pct_com_atraso | atraso_medio_dias |
|---|---|---|---|---|
| Palmas | 167 | 55 | 32.9 | 6.8 |
| Goiânia | 387 | 79 | 20.4 | 6.7 |
| Brasília | 503 | 102 | 20.3 | 6.3 |
| Uberlândia | 225 | 45 | 20.0 | 7.3 |
| Anápolis | 264 | 50 | 18.9 | 6.4 |

## Consulta 5 — CTE: categorias que concentram valor (participação no total)

| categoria_material | movimentacoes | valor_total | pct_do_total |
|---|---|---|---|
| Equipamentos | 335 | 15667826.55 | 57.0 |
| Eletrônicos | 170 | 5129763.14 | 18.7 |
| Peças de Reposição | 247 | 2924993.13 | 10.6 |
| Ferramentas | 375 | 2393323.22 | 8.7 |
| Uniformes | 297 | 794337.98 | 2.9 |
| Material de Escritório | 376 | 565650.73 | 2.1 |

## Consulta 6 — Window function: ranking mensal e variação vs. mês anterior

| mes | movimentacoes | valor_total | valor_mes_anterior | variacao_pct | ranking_do_mes |
|---|---|---|---|---|---|
| 2025-01 | 150 | 2237552.23 |  |  | 6 |
| 2025-02 | 135 | 1672584.38 | 2237552.23 | -25.2 | 11 |
| 2025-03 | 160 | 2984353.74 | 1672584.38 | 78.4 | 2 |
| 2025-04 | 155 | 2248604.6 | 2984353.74 | -24.7 | 5 |
| 2025-05 | 119 | 1628859.85 | 2248604.6 | -27.6 | 12 |
| 2025-06 | 139 | 2017928.39 | 1628859.85 | 23.9 | 9 |
| 2025-07 | 164 | 2110744.55 | 2017928.39 | 4.6 | 7 |
| 2025-08 | 165 | 3171863.74 | 2110744.55 | 50.3 | 1 |
| 2025-09 | 135 | 1711649.51 | 3171863.74 | -46.0 | 10 |
| 2025-10 | 152 | 2080745.29 | 1711649.51 | 21.6 | 8 |
| 2025-11 | 149 | 2631062.17 | 2080745.29 | 26.4 | 4 |
| 2025-12 | 177 | 2979946.3 | 2631062.17 | 13.3 | 3 |

## Consulta 7 — Window function: top 3 movimentações de maior valor por categoria

| categoria_material | id_movimentacao | data | centro_distribuicao | valor_total |
|---|---|---|---|---|
| Eletrônicos | MOV-00544 | 2025-09-27 | Uberlândia | 103387.25 |
| Eletrônicos | MOV-01036 | 2025-06-28 | Brasília | 96117.75 |
| Eletrônicos | MOV-01618 | 2025-05-13 | Palmas | 93950.0 |
| Equipamentos | MOV-01060 | 2025-03-15 | Uberlândia | 148483.2 |
| Equipamentos | MOV-00098 | 2025-02-08 | Uberlândia | 138799.1 |
| Equipamentos | MOV-00214 | 2025-07-31 | Anápolis | 137406.72 |
| Ferramentas | MOV-00675 | 2025-03-26 | Anápolis | 22385.75 |
| Ferramentas | MOV-01455 | 2025-12-03 | Goiânia | 20301.75 |
| Ferramentas | MOV-00183 | 2025-09-03 | Goiânia | 20263.44 |
| Material de Escritório | MOV-00932 | 2025-06-13 | Uberlândia | 5435.5 |
| Material de Escritório | MOV-01031 | 2025-08-16 | Goiânia | 5189.5 |
| Material de Escritório | MOV-01018 | 2025-04-05 | Brasília | 5064.96 |
| Peças de Reposição | MOV-00603 | 2025-08-31 | Uberlândia | 43700.75 |
| Peças de Reposição | MOV-00042 | 2025-08-31 | Anápolis | 41551.44 |
| Peças de Reposição | MOV-01534 | 2025-01-02 | Goiânia | 38096.08 |
| Uniformes | MOV-01581 | 2025-08-08 | Goiânia | 9127.75 |
| Uniformes | MOV-00351 | 2025-12-09 | Palmas | 9076.5 |
| Uniformes | MOV-00699 | 2025-12-03 | Palmas | 8180.64 |

## Consulta 8 — Desempenho por equipe: conclusão e atraso

| equipe_responsavel | movimentacoes | pct_concluidas | pct_atraso_sobre_total |
|---|---|---|---|
| Equipe Delta | 452 | 87.4 | 20.1 |
| Equipe Alfa | 491 | 86.4 | 18.1 |
| Equipe Charlie | 403 | 85.6 | 14.1 |
| Equipe Bravo | 454 | 84.1 | 20.7 |

## Consulta 9 — Atraso por tipo de movimentação (onde o processo mais falha)

| tipo_movimentacao | concluidas | pct_com_atraso |
|---|---|---|
| Transferência | 269 | 37.9 |
| Inventário | 148 | 22.3 |
| Saída | 582 | 18.7 |
| Entrada | 547 | 15.9 |
