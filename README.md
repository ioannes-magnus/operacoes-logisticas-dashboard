# Operações Logísticas e Controle Patrimonial — Projeto de Portfólio de Dados

**Walnir João da Silva e Souza** · Python · SQL · Excel · Power BI

> **Dados 100% sintéticos.** Toda a base foi gerada por script, com semente fixa,
> apenas para demonstrar tratamento de dados, consultas SQL, indicadores e
> visualização. Não representa dados reais de nenhuma empresa, órgão público
> ou do Exército Brasileiro.

## Objetivo

Demonstrar, em um projeto de ponta a ponta, as competências dos meus
certificados recentes — **Power BI Intermediário** (Santander Open Academy),
**SQL para Iniciantes** (Cursa), **Python Essentials 1** (Cisco, com selo
digital), **Excel na Prática** (Fundação Bradesco) e **FluêncIA em IA**
(Fundação Bradesco) — aplicadas a um problema que conheço da prática:
**operações logísticas, controle patrimonial e acompanhamento de indicadores**,
a partir da minha experiência de gestão de processos e liderança de equipes no
Batalhão da Guarda Presidencial (BGP), desde 2022.

## O problema

Uma operação com 5 centros de distribuição movimenta materiais de 6 categorias
ao longo de 12 meses. A gestão precisa responder:

- Quanto valor está sendo movimentado, onde e em quais categorias?
- As movimentações são concluídas no prazo? Onde o atraso se concentra?
- Quais indicadores devem existir, com definição única e responsável claro
  (curadoria/governança de BI)?

## Dados

Base sintética de **1.800 movimentações** (jan–dez/2025), com data, centro de
distribuição, categoria de material, tipo de movimentação (entrada, saída,
transferência, inventário), quantidade, valores, equipe responsável,
fornecedor, status, prazo e dias de atraso.

A base **bruta** foi gerada com inconsistências propositais, para o tratamento
ser parte demonstrável do projeto:

| Problema plantado | Tratamento aplicado |
|---|---|
| 30 linhas duplicadas | Deduplicação pelo `id_movimentacao` |
| Nulos em fornecedor (4%) | Preenchidos como "Não informado" |
| 27 valores unitários nulos | Preenchidos pela mediana da categoria; total recalculado |
| Categorias/status com caixa e espaços variados | `strip` + padronização de capitalização |
| 8% das datas em `dd/mm/aaaa` | Conversão com formato misto para data única |
| 10 quantidades negativas | Correção de sinal (erro de digitação) |

## Ferramentas e estrutura do projeto

```
portfolio-dados-walnir/
├── README.md                          ← este arquivo
├── dashboard.html                     ← dashboard autocontido (abrir no navegador)
├── portfolio_operacoes_logisticas.xlsx← Excel: base tratada, KPIs e gráficos nativos
├── dados/
│   ├── operacoes_logisticas_bruta.csv ← base bruta, com as inconsistências
│   ├── operacoes_logisticas.csv       ← base tratada (1.800 linhas)
│   └── resumo_kpis.json               ← KPIs calculados pelo script
├── python/
│   └── gerar_e_tratar_dados.py        ← gera, trata, calcula KPIs e exporta tudo
├── sql/
│   ├── consultas.sql                  ← 9 consultas comentadas em português
│   ├── resultados.md                  ← resultados reais das consultas executadas
│   └── operacoes.db                   ← banco SQLite (fato + dimensão de centros)
└── powerbi/
    ├── medidas_dax.txt                ← medidas DAX prontas para colar
    └── power_query_m.txt              ← código Power Query (M) com instruções
```

## Como rodar

```bash
pip install pandas openpyxl
python3 python/gerar_e_tratar_dados.py
```

O script regenera a base bruta e a tratada, o banco SQLite, a planilha Excel,
o `dashboard.html` e o resumo de KPIs — sempre com os mesmos números (semente
fixa). As consultas de `sql/consultas.sql` podem ser executadas em qualquer
cliente SQLite sobre `sql/operacoes.db`; os resultados estão em
`sql/resultados.md`. No Power BI Desktop, importe
`dados/operacoes_logisticas.csv` e cole as medidas de `powerbi/medidas_dax.txt`.

## KPIs principais

| Indicador | Definição | Valor |
|---|---|---|
| Total de movimentações | Contagem de registros tratados | 1.800 |
| Valor movimentado | Σ quantidade × valor unitário | R$ 27.475.894,75 |
| Quantidade de itens | Σ quantidade | 23.354 |
| Ticket médio | Valor movimentado ÷ movimentações | R$ 15.264,39 |
| % concluídas | Concluídas ÷ total | 85,9% |
| % canceladas | Canceladas ÷ total | 4,7% |
| % com atraso | Concluídas com atraso ÷ concluídas | 21,4% |
| % no prazo | Concluídas sem atraso ÷ concluídas | 78,6% |
| Atraso médio | Média de dias, só das atrasadas | 6,6 dias |

O glossário completo — definição, fórmula, fonte e responsável de cada
indicador — está no `dashboard.html`, no espírito de curadoria de BI: cada
indicador tem um significado único e um dono.

## Principais insights

1. **Equipamentos concentra 57,0% do valor movimentado**
   (R$ 15,67 milhões de R$ 27,48 milhões). É a categoria que mais justifica
   controle patrimonial rigoroso, conferência e inventário frequente.
2. **Palmas é o centro que mais atrasa:** 32,9% das movimentações concluídas
   com atraso, contra 21,4% na média geral e 18,9% no melhor centro
   (Anápolis). É o primeiro lugar para investigar causa — rota, equipe ou prazo.
3. **Transferência é o tipo de movimentação mais crítico:** 37,9% de atraso,
   bem acima de entrada (15,9%) e saída (18,7%). O problema está no fluxo
   entre centros, não no recebimento ou na expedição.
4. **Concluir não é o problema; cumprir o prazo é.** 85,9% das movimentações
   são concluídas, mas só 78,6% das concluídas chegam no prazo, com atraso
   médio de 6,6 dias quando atrasam.
5. **Brasília concentra a operação:** R$ 9,25 milhões (33,7% do valor), o que
   pede atenção proporcional em governança de indicadores e qualidade de dados.

## O que este projeto demonstra

- **Python/pandas:** geração e tratamento de dados, limpeza documentada,
  colunas derivadas, cálculo de KPIs e exportação para CSV, SQLite, Excel e HTML.
- **SQL:** filtros, agregações, JOIN com tabela dimensão, CTEs e window
  functions (`LAG`, `RANK`, `ROW_NUMBER`) — consultas comentadas e executadas.
- **Excel:** base tratada com filtro, tabela de KPIs e gráficos nativos
  (barras por centro/categoria e linha de evolução mensal).
- **Power BI:** medidas DAX dos mesmos KPIs e código Power Query (M) de
  importação e padronização, prontos para colar no Power BI Desktop.
- **Curadoria de BI:** glossário de indicadores com definição, fórmula, fonte
  e responsável — o mesmo cuidado que uma área de BI precisa para não ter
  indicadores duplicados ou divergentes entre relatórios.

## Como apresento em 1 minuto (entrevista)

> "Eu montei um projeto de portfólio de operações logísticas com dados
> sintéticos, porque queria transformar meus certificados em prova de
> trabalho. Gerei em Python uma base de 1.800 movimentações de 12 meses, com
> problemas reais de qualidade de dados plantados — duplicados, nulos, datas
> em formatos diferentes — e tratei tudo de forma documentada. Depois calculei
> os KPIs, escrevi nove consultas SQL com JOIN, CTE e window functions,
> montei a planilha no Excel, as medidas DAX pro Power BI e um dashboard com
> glossário de indicadores. Os achados principais: equipamentos concentra
> 57% do valor, o centro de Palmas atrasa 32,9% das entregas e transferência
> entre centros é o fluxo mais crítico, com 37,9% de atraso. É o mesmo tipo
> de leitura de indicadores que eu fazia na prática com controle patrimonial
> e gestão de processos no BGP, agora com as ferramentas de dados."

## Limitações honestas

- Os dados são sintéticos e os padrões (ex.: Palmas atrasando mais) foram
  plantados na geração para serem encontrados na análise.
- Este é um projeto de estudo/portfólio: não afirma experiência profissional
  prévia como analista de BI ou de dados.
- O arquivo `.pbix` não é gerado aqui; o Power BI entra pelas medidas DAX e
  pelo código Power Query prontos para colar no Power BI Desktop.
