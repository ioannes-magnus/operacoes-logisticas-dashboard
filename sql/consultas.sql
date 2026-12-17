-- ============================================================
-- Projeto de portfólio — Operações Logísticas e Controle Patrimonial
-- Walnir João da Silva e Souza
--
-- Dados 100% SINTÉTICOS (gerados em Python), apenas para demonstração.
-- Banco: sql/operacoes.db (SQLite), criado por python/gerar_e_tratar_dados.py
-- Tabelas: movimentacoes (fato) e centros (dimensão)
-- ============================================================

-- 1) Visão geral: total de movimentações e valor movimentado
SELECT
    COUNT(*)                         AS total_movimentacoes,
    SUM(quantidade)                  AS quantidade_total_itens,
    ROUND(SUM(valor_total), 2)       AS valor_total_movimentado,
    ROUND(AVG(valor_total), 2)       AS ticket_medio
FROM movimentacoes;

-- 2) Filtro + agregação: valor e quantidade por centro de distribuição
SELECT
    centro_distribuicao,
    COUNT(*)                   AS movimentacoes,
    SUM(quantidade)            AS itens,
    ROUND(SUM(valor_total), 2) AS valor_total
FROM movimentacoes
WHERE status = 'Concluída'
GROUP BY centro_distribuicao
ORDER BY valor_total DESC;

-- 3) JOIN com a dimensão de centros: desempenho por região
SELECT
    c.regiao,
    COUNT(*)                   AS movimentacoes,
    ROUND(SUM(m.valor_total), 2) AS valor_total
FROM movimentacoes AS m
INNER JOIN centros AS c
    ON c.centro_distribuicao = m.centro_distribuicao
GROUP BY c.regiao
ORDER BY valor_total DESC;

-- 4) Taxa de atraso por centro (só movimentações concluídas)
SELECT
    centro_distribuicao,
    COUNT(*) AS concluidas,
    SUM(CASE WHEN dias_atraso > 0 THEN 1 ELSE 0 END) AS com_atraso,
    ROUND(100.0 * AVG(CASE WHEN dias_atraso > 0 THEN 1 ELSE 0 END), 1) AS pct_com_atraso,
    ROUND(AVG(CASE WHEN dias_atraso > 0 THEN dias_atraso END), 1) AS atraso_medio_dias
FROM movimentacoes
WHERE status = 'Concluída'
GROUP BY centro_distribuicao
ORDER BY pct_com_atraso DESC;

-- 5) CTE: categorias que concentram valor (participação no total)
WITH por_categoria AS (
    SELECT
        categoria_material,
        COUNT(*) AS movimentacoes,
        SUM(valor_total) AS valor_total
    FROM movimentacoes
    GROUP BY categoria_material
)
SELECT
    categoria_material,
    movimentacoes,
    ROUND(valor_total, 2) AS valor_total,
    ROUND(100.0 * valor_total / (SELECT SUM(valor_total) FROM por_categoria), 1) AS pct_do_total
FROM por_categoria
ORDER BY valor_total DESC;

-- 6) Window function: ranking mensal e variação vs. mês anterior
WITH mensal AS (
    SELECT
        mes,
        COUNT(*) AS movimentacoes,
        SUM(valor_total) AS valor_total
    FROM movimentacoes
    GROUP BY mes
)
SELECT
    mes,
    movimentacoes,
    ROUND(valor_total, 2) AS valor_total,
    ROUND(LAG(valor_total) OVER (ORDER BY mes), 2) AS valor_mes_anterior,
    ROUND(100.0 * (valor_total - LAG(valor_total) OVER (ORDER BY mes))
          / LAG(valor_total) OVER (ORDER BY mes), 1) AS variacao_pct,
    RANK() OVER (ORDER BY valor_total DESC) AS ranking_do_mes
FROM mensal
ORDER BY mes;

-- 7) Window function: top 3 movimentações de maior valor por categoria
SELECT categoria_material, id_movimentacao, data, centro_distribuicao, valor_total
FROM (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY categoria_material
            ORDER BY valor_total DESC
        ) AS posicao
    FROM movimentacoes
)
WHERE posicao <= 3
ORDER BY categoria_material, posicao;

-- 8) Desempenho por equipe: conclusão e atraso
SELECT
    equipe_responsavel,
    COUNT(*) AS movimentacoes,
    ROUND(100.0 * AVG(CASE WHEN status = 'Concluída' THEN 1 ELSE 0 END), 1) AS pct_concluidas,
    ROUND(100.0 * AVG(CASE WHEN status = 'Concluída' AND dias_atraso > 0 THEN 1 ELSE 0 END), 1) AS pct_atraso_sobre_total
FROM movimentacoes
GROUP BY equipe_responsavel
ORDER BY pct_concluidas DESC;

-- 9) Atraso por tipo de movimentação (onde o processo mais falha)
SELECT
    tipo_movimentacao,
    COUNT(*) AS concluidas,
    ROUND(100.0 * AVG(CASE WHEN dias_atraso > 0 THEN 1 ELSE 0 END), 1) AS pct_com_atraso
FROM movimentacoes
WHERE status = 'Concluída'
GROUP BY tipo_movimentacao
ORDER BY pct_com_atraso DESC;
