#!/usr/bin/env python3
"""
Projeto de portfólio — Operações Logísticas e Controle Patrimonial
Autor do projeto: Walnir João da Silva e Souza

ATENÇÃO: todos os dados são 100% SINTÉTICOS, gerados por este script com
semente fixa. Não representam dados reais de nenhuma empresa, órgão público
ou do Exército Brasileiro. Servem apenas para demonstrar tratamento de
dados, SQL, KPIs e visualização.

O que o script faz:
1. Gera uma base bruta de movimentações logísticas (12 meses) com
   inconsistências propositais: duplicados, nulos, categorias com
   caixa/espaços diferentes, datas em formatos mistos e quantidades
   negativas.
2. Trata a base: padroniza textos e datas, remove duplicados, corrige
   sinais, preenche nulos de forma documentada e cria colunas derivadas.
3. Calcula os KPIs do projeto.
4. Exporta: base bruta e tratada (CSV), resumo de KPIs (JSON), banco
   SQLite para as consultas SQL, planilha Excel com gráficos e o
   dashboard.html autocontido.

Como rodar:  python3 python/gerar_e_tratar_dados.py
Requer: pandas e openpyxl (pip install pandas openpyxl).
"""

import json
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEMENTE = 42
random.seed(SEMENTE)

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"
PASTA_SQL = RAIZ / "sql"
PASTA_DADOS.mkdir(parents=True, exist_ok=True)
PASTA_SQL.mkdir(parents=True, exist_ok=True)

CENTROS = ["Brasília", "Goiânia", "Anápolis", "Uberlândia", "Palmas"]
CATEGORIAS = {
    "Equipamentos": (800, 6500),
    "Ferramentas": (60, 900),
    "Uniformes": (45, 380),
    "Material de Escritório": (8, 220),
    "Peças de Reposição": (90, 1800),
    "Eletrônicos": (250, 4200),
}
TIPOS = ["Entrada", "Saída", "Transferência", "Inventário"]
EQUIPES = ["Equipe Alfa", "Equipe Bravo", "Equipe Charlie", "Equipe Delta"]
FORNECEDORES = ["Fornecedor A", "Fornecedor B", "Fornecedor C", "Fornecedor D", "Fornecedor E"]


def gerar_base_bruta(n=1800):
    """Gera movimentações sintéticas de jan a dez/2025, com sujeira proposital."""
    inicio = date(2025, 1, 1)
    linhas = []
    for i in range(1, n + 1):
        dia = inicio + timedelta(days=random.randint(0, 364))
        categoria = random.choices(
            list(CATEGORIAS), weights=[18, 20, 16, 22, 14, 10]
        )[0]
        minimo, maximo = CATEGORIAS[categoria]
        valor_unitario = round(random.uniform(minimo, maximo), 2)
        quantidade = random.randint(1, 25)
        tipo = random.choices(TIPOS, weights=[34, 38, 18, 10])[0]
        status = random.choices(
            ["Concluída", "Pendente", "Cancelada"], weights=[86, 9, 5]
        )[0]
        prazo = random.randint(1, 15)
        # Atraso mais provável em transferências e no centro de Palmas (padrão plantado).
        centro = random.choices(CENTROS, weights=[34, 24, 16, 15, 11])[0]
        prob_atraso = 0.16
        if tipo == "Transferência":
            prob_atraso += 0.14
        if centro == "Palmas":
            prob_atraso += 0.12
        dias_atraso = random.randint(1, 12) if random.random() < prob_atraso else 0
        if status != "Concluída":
            dias_atraso = 0

        linhas.append(
            {
                "id_movimentacao": f"MOV-{i:05d}",
                "data": dia.isoformat(),
                "centro_distribuicao": centro,
                "categoria_material": categoria,
                "tipo_movimentacao": tipo,
                "quantidade": quantidade,
                "valor_unitario": valor_unitario,
                "valor_total": round(quantidade * valor_unitario, 2),
                "equipe_responsavel": random.choice(EQUIPES),
                "fornecedor": random.choice(FORNECEDORES),
                "status": status,
                "prazo_dias": prazo,
                "dias_atraso": dias_atraso,
            }
        )

    df = pd.DataFrame(linhas)

    # --- Inconsistências propositais (documentadas no README) ---
    # 1) Duplicados exatos: 30 linhas repetidas.
    duplicadas = df.sample(30, random_state=SEMENTE)
    df = pd.concat([df, duplicadas], ignore_index=True)

    # 2) Nulos: fornecedor (4%) e valor_unitario (1,5%).
    idx = df.sample(frac=0.04, random_state=1).index
    df.loc[idx, "fornecedor"] = None
    idx = df.sample(frac=0.015, random_state=2).index
    df.loc[idx, "valor_unitario"] = None

    # 3) Categorias/status com caixa e espaços diferentes.
    idx = df.sample(frac=0.05, random_state=3).index
    df.loc[idx, "categoria_material"] = df.loc[idx, "categoria_material"].str.upper()
    idx = df.sample(frac=0.03, random_state=4).index
    df.loc[idx, "status"] = " " + df.loc[idx, "status"].str.lower() + " "

    # 4) Datas em formato brasileiro dd/mm/aaaa em 8% das linhas.
    idx = df.sample(frac=0.08, random_state=5).index
    df.loc[idx, "data"] = pd.to_datetime(df.loc[idx, "data"]).dt.strftime("%d/%m/%Y")

    # 5) Quantidades negativas em 10 linhas (erro de digitação).
    idx = df.sample(10, random_state=6).index
    df.loc[idx, "quantidade"] = -df.loc[idx, "quantidade"]

    return df.sample(frac=1, random_state=SEMENTE).reset_index(drop=True)


def tratar(df_bruto):
    """Limpeza e padronização, retornando (df_tratado, relatorio)."""
    relatorio = {"linhas_brutas": int(len(df_bruto))}
    df = df_bruto.copy()

    # Textos: remover espaços e padronizar capitalização.
    for coluna in ["centro_distribuicao", "categoria_material", "tipo_movimentacao",
                   "equipe_responsavel", "status"]:
        df[coluna] = df[coluna].astype(str).str.strip().str.title()
    df["categoria_material"] = df["categoria_material"].replace(
        {"Material De Escritório": "Material de Escritório",
         "Peças De Reposição": "Peças de Reposição"}
    )
    df["status"] = df["status"].replace(
        {"Concluida": "Concluída", "Concluída": "Concluída"}
    )
    df["fornecedor"] = df["fornecedor"].fillna("Não informado")

    # Datas: aceitar ISO e dd/mm/aaaa.
    df["data"] = pd.to_datetime(df["data"], format="mixed", dayfirst=True)

    # Duplicados pelo id da movimentação.
    antes = len(df)
    df = df.drop_duplicates(subset="id_movimentacao", keep="first")
    relatorio["duplicados_removidos"] = int(antes - len(df))

    # Quantidade: corrigir sinal de erros de digitação.
    relatorio["quantidades_corrigidas"] = int((df["quantidade"] < 0).sum())
    df["quantidade"] = df["quantidade"].abs()

    # Valor unitário nulo: preencher com a mediana da categoria e recalcular total.
    relatorio["valores_unitarios_preenchidos"] = int(df["valor_unitario"].isna().sum())
    medianas = df.groupby("categoria_material")["valor_unitario"].transform("median")
    df["valor_unitario"] = df["valor_unitario"].fillna(medianas).round(2)
    df["valor_total"] = (df["quantidade"] * df["valor_unitario"]).round(2)

    # Colunas derivadas para análise.
    df["mes"] = df["data"].dt.to_period("M").astype(str)
    df["com_atraso"] = df["dias_atraso"] > 0
    df["no_prazo"] = (df["status"] == "Concluída") & (df["dias_atraso"] == 0)

    df = df.sort_values("data").reset_index(drop=True)
    relatorio["linhas_tratadas"] = int(len(df))
    return df, relatorio


def calcular_kpis(df):
    concluidas = df[df["status"] == "Concluída"]
    kpis = {
        "total_movimentacoes": int(len(df)),
        "valor_total_movimentado": round(float(df["valor_total"].sum()), 2),
        "quantidade_total_itens": int(df["quantidade"].sum()),
        "ticket_medio": round(float(df["valor_total"].mean()), 2),
        "pct_concluidas": round(100 * len(concluidas) / len(df), 1),
        "pct_canceladas": round(100 * (df["status"] == "Cancelada").mean(), 1),
        "pct_com_atraso": round(100 * concluidas["com_atraso"].mean(), 1),
        "atraso_medio_dias": round(float(concluidas.loc[concluidas["com_atraso"], "dias_atraso"].mean()), 1),
        "pct_no_prazo": round(100 * concluidas["no_prazo"].mean(), 1),
    }
    por_centro = (
        df.groupby("centro_distribuicao")
        .agg(movimentacoes=("id_movimentacao", "count"),
             valor_total=("valor_total", "sum"))
        .round(2).sort_values("valor_total", ascending=False)
    )
    atraso_centro = (
        concluidas.groupby("centro_distribuicao")["com_atraso"].mean().mul(100).round(1)
        .sort_values(ascending=False)
    )
    por_categoria = (
        df.groupby("categoria_material")
        .agg(movimentacoes=("id_movimentacao", "count"),
             valor_total=("valor_total", "sum"))
        .round(2).sort_values("valor_total", ascending=False)
    )
    por_mes = (
        df.groupby("mes")
        .agg(movimentacoes=("id_movimentacao", "count"),
             valor_total=("valor_total", "sum"))
        .round(2)
    )
    por_tipo = df["tipo_movimentacao"].value_counts()
    atraso_tipo = (
        concluidas.groupby("tipo_movimentacao")["com_atraso"].mean().mul(100).round(1)
        .sort_values(ascending=False)
    )
    return kpis, por_centro, atraso_centro, por_categoria, por_mes, por_tipo, atraso_tipo


def exportar_excel(df, kpis, por_centro, por_categoria, por_mes):
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, LineChart, Reference
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils.dataframe import dataframe_to_rows

    caminho = RAIZ / "portfolio_operacoes_logisticas.xlsx"
    wb = Workbook()
    cabecalho = PatternFill("solid", fgColor="1F4E79")
    fonte_branca = Font(color="FFFFFF", bold=True)

    def preencher(ws, dados):
        for linha in dataframe_to_rows(dados, index=False, header=True):
            ws.append(linha)
        for celula in ws[1]:
            celula.fill = cabecalho
            celula.font = fonte_branca
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

    ws = wb.active
    ws.title = "Base tratada"
    preencher(ws, df.assign(data=df["data"].dt.date))

    ws_kpi = wb.create_sheet("KPIs")
    ws_kpi.append(["Indicador", "Valor"])
    rotulos = {
        "total_movimentacoes": "Total de movimentações",
        "valor_total_movimentado": "Valor total movimentado (R$)",
        "quantidade_total_itens": "Quantidade total de itens",
        "ticket_medio": "Ticket médio por movimentação (R$)",
        "pct_concluidas": "% concluídas",
        "pct_canceladas": "% canceladas",
        "pct_com_atraso": "% concluídas com atraso",
        "atraso_medio_dias": "Atraso médio (dias, só atrasadas)",
        "pct_no_prazo": "% concluídas no prazo",
    }
    for chave, rotulo in rotulos.items():
        ws_kpi.append([rotulo, kpis[chave]])
    for celula in ws_kpi[1]:
        celula.fill = cabecalho
        celula.font = fonte_branca
    ws_kpi.column_dimensions["A"].width = 42
    ws_kpi.column_dimensions["B"].width = 20

    ws_centro = wb.create_sheet("Por centro")
    preencher(ws_centro, por_centro.reset_index())
    grafico = BarChart()
    grafico.title = "Valor movimentado por centro (R$)"
    grafico.add_data(Reference(ws_centro, min_col=3, min_row=1, max_row=ws_centro.max_row),
                     titles_from_data=True)
    grafico.set_categories(Reference(ws_centro, min_col=1, min_row=2, max_row=ws_centro.max_row))
    ws_centro.add_chart(grafico, "E2")

    ws_cat = wb.create_sheet("Por categoria")
    preencher(ws_cat, por_categoria.reset_index())
    grafico2 = BarChart()
    grafico2.title = "Valor movimentado por categoria (R$)"
    grafico2.add_data(Reference(ws_cat, min_col=3, min_row=1, max_row=ws_cat.max_row),
                      titles_from_data=True)
    grafico2.set_categories(Reference(ws_cat, min_col=1, min_row=2, max_row=ws_cat.max_row))
    ws_cat.add_chart(grafico2, "E2")

    ws_mes = wb.create_sheet("Por mês")
    preencher(ws_mes, por_mes.reset_index())
    grafico3 = LineChart()
    grafico3.title = "Evolução mensal do valor movimentado (R$)"
    grafico3.add_data(Reference(ws_mes, min_col=3, min_row=1, max_row=ws_mes.max_row),
                      titles_from_data=True)
    grafico3.set_categories(Reference(ws_mes, min_col=1, min_row=2, max_row=ws_mes.max_row))
    ws_mes.add_chart(grafico3, "E2")

    wb.save(caminho)
    return caminho


def pct(valor):
    return f"{valor:.1f}%".replace(".", ",")


def brl(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_dashboard(kpis, por_centro, atraso_centro, por_categoria, por_mes, atraso_tipo, relatorio):
    def barras(dados, formato):
        maximo = max(v for _, v in dados) or 1
        linhas = ""
        for rotulo, valor in dados:
            largura = round(100 * valor / maximo, 1)
            linhas += (
                f'<div class="barra-linha"><span class="barra-rotulo">{rotulo}</span>'
                f'<div class="barra-trilho"><div class="barra" style="width:{largura}%"></div></div>'
                f'<span class="barra-valor">{formato(valor)}</span></div>'
            )
        return linhas

    meses = list(por_mes.index)
    valores_mes = [float(v) for v in por_mes["valor_total"]]
    maximo_mes = max(valores_mes) or 1
    pontos = " ".join(
        f"{40 + i * (640 / max(len(meses) - 1, 1)):.0f},{210 - 180 * v / maximo_mes:.0f}"
        for i, v in enumerate(valores_mes)
    )
    rotulos_mes = "".join(
        f'<text x="{40 + i * (640 / max(len(meses) - 1, 1)):.0f}" y="232" '
        f'text-anchor="middle" font-size="11" fill="#5a6b7c">{m[5:]}/{m[2:4]}</text>'
        for i, m in enumerate(meses)
    )

    centro_mais_atraso = atraso_centro.index[0]
    tipo_mais_atraso = atraso_tipo.index[0]
    categoria_lider = por_categoria.index[0]
    pct_categoria = round(100 * float(por_categoria.iloc[0]["valor_total"]) / kpis["valor_total_movimentado"], 1)

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Operações Logísticas — Dashboard de Portfólio (dados sintéticos)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ font-family: "Segoe UI", Arial, sans-serif; margin: 0; background: #eef2f6; color: #1c2b3a; }}
  header {{ background: #1f4e79; color: #fff; padding: 28px 20px; }}
  header h1 {{ margin: 0 0 6px; font-size: 26px; }}
  header p {{ margin: 0; opacity: .9; }}
  .aviso {{ background: #fff3cd; border: 1px solid #e6c65c; padding: 12px 16px; margin: 18px auto 0; max-width: 1100px; border-radius: 8px; }}
  main {{ max-width: 1100px; margin: 0 auto; padding: 18px; display: grid; gap: 18px; }}
  .cartoes {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; }}
  .cartao {{ background: #fff; border-radius: 10px; padding: 16px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  .cartao .rotulo {{ font-size: 13px; color: #5a6b7c; text-transform: uppercase; letter-spacing: .04em; }}
  .cartao .valor {{ font-size: 26px; font-weight: 700; margin-top: 6px; color: #1f4e79; }}
  section {{ background: #fff; border-radius: 10px; padding: 20px; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  section h2 {{ margin-top: 0; font-size: 19px; color: #1f4e79; }}
  .barra-linha {{ display: grid; grid-template-columns: 170px 1fr 130px; gap: 10px; align-items: center; margin: 8px 0; }}
  .barra-trilho {{ background: #e3ebf3; border-radius: 6px; height: 20px; }}
  .barra {{ background: #2e75b6; border-radius: 6px; height: 20px; }}
  .barra-valor {{ text-align: right; font-variant-numeric: tabular-nums; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ border-bottom: 1px solid #dbe4ee; padding: 9px; text-align: left; vertical-align: top; }}
  th {{ background: #1f4e79; color: #fff; }}
  ul {{ line-height: 1.65; }}
  footer {{ max-width: 1100px; margin: 0 auto; padding: 0 18px 28px; color: #5a6b7c; font-size: 14px; }}
  @media (max-width: 640px) {{ .barra-linha {{ grid-template-columns: 110px 1fr 100px; }} }}
</style>
</head>
<body>
<header>
  <h1>Operações Logísticas e Controle Patrimonial</h1>
  <p>Dashboard de portfólio de Walnir João da Silva e Souza — Python, SQL, Excel e Power BI</p>
</header>
<div class="aviso"><strong>Dados 100% sintéticos:</strong> base gerada por script para fins de portfólio.
Não representa dados reais de nenhuma empresa, órgão público ou do Exército Brasileiro.</div>
<main>
  <div class="cartoes">
    <div class="cartao"><div class="rotulo">Movimentações</div><div class="valor">{kpis['total_movimentacoes']:,}</div></div>
    <div class="cartao"><div class="rotulo">Valor movimentado</div><div class="valor">{brl(kpis['valor_total_movimentado'])}</div></div>
    <div class="cartao"><div class="rotulo">Concluídas</div><div class="valor">{pct(kpis['pct_concluidas'])}</div></div>
    <div class="cartao"><div class="rotulo">Concluídas no prazo</div><div class="valor">{pct(kpis['pct_no_prazo'])}</div></div>
    <div class="cartao"><div class="rotulo">Com atraso</div><div class="valor">{pct(kpis['pct_com_atraso'])}</div></div>
    <div class="cartao"><div class="rotulo">Atraso médio</div><div class="valor">{str(kpis['atraso_medio_dias']).replace('.', ',')} dias</div></div>
    <div class="cartao"><div class="rotulo">Ticket médio</div><div class="valor">{brl(kpis['ticket_medio'])}</div></div>
    <div class="cartao"><div class="rotulo">Canceladas</div><div class="valor">{pct(kpis['pct_canceladas'])}</div></div>
  </div>

  <section>
    <h2>Valor movimentado por centro de distribuição</h2>
    {barras([(c, float(v)) for c, v in por_centro['valor_total'].items()], brl)}
  </section>

  <section>
    <h2>Valor movimentado por categoria de material</h2>
    {barras([(c, float(v)) for c, v in por_categoria['valor_total'].items()], brl)}
  </section>

  <section>
    <h2>Evolução mensal do valor movimentado (2025)</h2>
    <svg viewBox="0 0 720 245" width="100%" role="img" aria-label="Gráfico de linha da evolução mensal">
      <polyline points="{pontos}" fill="none" stroke="#2e75b6" stroke-width="3"/>
      {rotulos_mes}
    </svg>
  </section>

  <section>
    <h2>% de movimentações concluídas com atraso, por centro</h2>
    {barras([(c, float(v)) for c, v in atraso_centro.items()], pct)}
  </section>

  <section>
    <h2>Insights</h2>
    <ul>
      <li><strong>{categoria_lider}</strong> concentra {pct(pct_categoria)} do valor movimentado — é a categoria que mais merece controle patrimonial e conferência.</li>
      <li>O centro de <strong>{centro_mais_atraso}</strong> tem a maior taxa de atraso ({pct(float(atraso_centro.iloc[0]))} das concluídas), bem acima da média de {pct(kpis['pct_com_atraso'])}.</li>
      <li>Por tipo de movimentação, <strong>{tipo_mais_atraso}</strong> é o que mais atrasa ({pct(float(atraso_tipo.iloc[0]))}), o que sugere revisar prazos e rotas desse fluxo.</li>
      <li>Mesmo com {pct(kpis['pct_concluidas'])} de conclusão, só {pct(kpis['pct_no_prazo'])} das concluídas chegam no prazo — o problema não é concluir, é cumprir o prazo.</li>
      <li>Tratamento de dados: {relatorio['duplicados_removidos']} duplicados removidos, {relatorio['quantidades_corrigidas']} quantidades negativas corrigidas e {relatorio['valores_unitarios_preenchidos']} valores unitários preenchidos pela mediana da categoria.</li>
    </ul>
  </section>

  <section>
    <h2>Glossário de indicadores (curadoria de BI)</h2>
    <table>
      <tr><th>Indicador</th><th>Definição</th><th>Fórmula</th><th>Fonte</th><th>Responsável</th></tr>
      <tr><td>Valor movimentado</td><td>Soma do valor de todas as movimentações do período</td><td>SUM(quantidade × valor_unitario)</td><td>Base tratada (CSV/SQLite)</td><td>Analista de operações</td></tr>
      <tr><td>% concluídas</td><td>Parcela das movimentações com status Concluída</td><td>Concluídas ÷ total × 100</td><td>Campo status</td><td>Equipe de operações</td></tr>
      <tr><td>% com atraso</td><td>Concluídas com dias_atraso maior que zero</td><td>Atrasadas ÷ concluídas × 100</td><td>Campo dias_atraso</td><td>Analista de operações</td></tr>
      <tr><td>% no prazo</td><td>Concluídas sem nenhum dia de atraso</td><td>No prazo ÷ concluídas × 100</td><td>Campos status e dias_atraso</td><td>Equipe de operações</td></tr>
      <tr><td>Atraso médio</td><td>Média de dias de atraso apenas das atrasadas</td><td>AVG(dias_atraso) onde dias_atraso &gt; 0</td><td>Campo dias_atraso</td><td>Analista de operações</td></tr>
      <tr><td>Ticket médio</td><td>Valor médio por movimentação</td><td>Valor movimentado ÷ nº de movimentações</td><td>Base tratada</td><td>Analista de operações</td></tr>
    </table>
  </section>
</main>
<footer>Projeto de portfólio com dados sintéticos gerados em Python (semente fixa). Ferramentas: Python/pandas, SQL (SQLite), Excel e Power BI (medidas DAX e Power Query na pasta powerbi/).</footer>
</body>
</html>
"""
    caminho = RAIZ / "dashboard.html"
    caminho.write_text(html, encoding="utf-8")
    return caminho


def main():
    df_bruto = gerar_base_bruta()
    df_bruto.to_csv(PASTA_DADOS / "operacoes_logisticas_bruta.csv", index=False)

    df, relatorio = tratar(df_bruto)
    df_saida = df.copy()
    df_saida["data"] = df_saida["data"].dt.strftime("%Y-%m-%d")
    df_saida.to_csv(PASTA_DADOS / "operacoes_logisticas.csv", index=False)

    kpis, por_centro, atraso_centro, por_categoria, por_mes, por_tipo, atraso_tipo = calcular_kpis(df)

    resumo = {"relatorio_tratamento": relatorio, "kpis": kpis,
              "atraso_por_centro_pct": {k: float(v) for k, v in atraso_centro.items()},
              "atraso_por_tipo_pct": {k: float(v) for k, v in atraso_tipo.items()},
              "valor_por_centro": {k: float(v) for k, v in por_centro["valor_total"].items()},
              "valor_por_categoria": {k: float(v) for k, v in por_categoria["valor_total"].items()},
              "valor_por_mes": {k: float(v) for k, v in por_mes["valor_total"].items()}}
    (PASTA_DADOS / "resumo_kpis.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")

    # Banco SQLite para as consultas SQL (movimentações + dimensão de centros).
    banco = PASTA_SQL / "operacoes.db"
    if banco.exists():
        banco.unlink()
    conexao = sqlite3.connect(banco)
    df_saida.to_sql("movimentacoes", conexao, index=False)
    dimensao = pd.DataFrame({
        "centro_distribuicao": CENTROS,
        "uf": ["DF", "GO", "GO", "MG", "TO"],
        "regiao": ["Centro-Oeste", "Centro-Oeste", "Centro-Oeste", "Sudeste", "Norte"],
    })
    dimensao.to_sql("centros", conexao, index=False)
    conexao.close()

    excel = exportar_excel(df, kpis, por_centro, por_categoria, por_mes)
    dashboard = gerar_dashboard(kpis, por_centro, atraso_centro, por_categoria,
                                por_mes, atraso_tipo, relatorio)

    print("Relatório de tratamento:", relatorio)
    print("KPIs:", json.dumps(kpis, ensure_ascii=False))
    print("Arquivos gerados:")
    for caminho in [PASTA_DADOS / "operacoes_logisticas_bruta.csv",
                    PASTA_DADOS / "operacoes_logisticas.csv",
                    PASTA_DADOS / "resumo_kpis.json", banco, excel, dashboard]:
        print(" -", caminho)


if __name__ == "__main__":
    main()
