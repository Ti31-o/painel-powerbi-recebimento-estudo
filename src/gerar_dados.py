"""Gera o dataset fictício de recebimento/logística deste projeto de estudo.

Determinístico (seed fixa): rodar de novo reproduz exatamente os mesmos CSVs.
Nenhum dado real de empresa, fornecedor ou pessoa é usado — nomes são inventados.

Saídas em ../dados/:
  fato_recebimentos.csv, dim_data.csv, dim_fornecedor.csv, dim_produto.csv,
  dim_transportadora.csv, dim_centro.csv, painel-recebimento-dados.xlsx
  (uma aba por tabela) e kpis-esperados.json (valores que o Power BI deve mostrar).
"""
from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"
SEED = 20261227
INICIO = date(2026, 1, 1)
FIM = date(2026, 6, 30)
N_VISITAS = 320

FORNECEDORES = [
    ("F01", "Fornecedor Alfa (fictício)", "Eletrônicos"),
    ("F02", "Fornecedor Beta (fictício)", "Eletrodomésticos"),
    ("F03", "Fornecedor Gama (fictício)", "Móveis"),
    ("F04", "Fornecedor Delta (fictício)", "Informática"),
    ("F05", "Fornecedor Épsilon (fictício)", "Utilidades"),
    ("F06", "Fornecedor Zeta (fictício)", "Eletrônicos"),
    ("F07", "Fornecedor Eta (fictício)", "Eletrodomésticos"),
    ("F08", "Fornecedor Teta (fictício)", "Informática"),
    ("F09", "Fornecedor Iota (fictício)", "Móveis"),
    ("F10", "Fornecedor Kappa (fictício)", "Utilidades"),
    ("F11", "Fornecedor Lambda (fictício)", "Eletrônicos"),
    ("F12", "Fornecedor Mi (fictício)", "Informática"),
]
CATEGORIAS = ["Eletrônicos", "Eletrodomésticos", "Móveis", "Informática", "Utilidades"]
TRANSPORTADORAS = [
    ("T01", "Transportadora Norte (fictícia)"),
    ("T02", "Transportadora Sul (fictícia)"),
    ("T03", "Transportadora Leste (fictícia)"),
    ("T04", "Transportadora Oeste (fictícia)"),
    ("T05", "Transportadora Central (fictícia)"),
    ("T06", "Frota Própria (fictícia)"),
]
CENTROS = [
    ("CD01", "CD Baixada (fictício)", "RJ"),
    ("CD02", "CD Capital (fictício)", "RJ"),
    ("CD03", "CD Interior (fictício)", "SP"),
]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
DIAS_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
               "sexta-feira", "sábado", "domingo"]


def dim_data() -> list[dict]:
    linhas, d = [], INICIO
    while d <= FIM:
        linhas.append({
            "data": d.isoformat(),
            "ano": d.year,
            "mes": d.month,
            "nome_mes": MESES[d.month - 1],
            "ano_mes": d.strftime("%Y-%m"),
            "trimestre": f"T{(d.month - 1) // 3 + 1}",
            "dia": d.day,
            "dia_semana": DIAS_SEMANA[d.weekday()],
            "fim_de_semana": "Sim" if d.weekday() >= 5 else "Não",
        })
        d += timedelta(days=1)
    return linhas


def dim_produto(rng: random.Random) -> list[dict]:
    linhas = []
    for i in range(1, 41):
        categoria = CATEGORIAS[(i - 1) % len(CATEGORIAS)]
        linhas.append({
            "id_sku": f"SKU-{i:03d}",
            "produto": f"Produto fictício {i:03d}",
            "categoria": categoria,
            "caixas_por_pallet": rng.choice([10, 12, 15, 20, 24, 30]),
        })
    return linhas


def fato(rng: random.Random, produtos: list[dict]) -> list[dict]:
    linhas = []
    id_linha = 0
    dias_periodo = (FIM - INICIO).days
    for visita in range(1, N_VISITAS + 1):
        id_visita = f"V{visita:04d}"
        fornecedor = rng.choice(FORNECEDORES)
        transportadora = rng.choice(TRANSPORTADORAS)
        centro = rng.choices(CENTROS, weights=[6, 3, 1])[0]
        # Margem de 7 dias nas pontas: data_recebimento (prevista -1..+7)
        # fica sempre dentro do semestre coberto por dim_data.
        data_prevista = INICIO + timedelta(days=rng.randint(7, dias_periodo - 7))
        # Atraso: maioria no prazo ou 1 dia; cauda de atrasos maiores.
        atraso = rng.choices([-1, 0, 1, 2, 3, 5, 7],
                             weights=[10, 58, 17, 8, 4, 2, 1])[0]
        data_recebimento = data_prevista + timedelta(days=atraso)
        # Mesma visita pode trazer SKUs diferentes: uma linha por SKU,
        # contagem separada por produto (regra do recebimento real).
        skus_visita = rng.sample(produtos, k=rng.randint(1, 5))
        for produto in skus_visita:
            id_linha += 1
            pallets_esperados = rng.randint(1, 12)
            caixas_esperadas = pallets_esperados * produto["caixas_por_pallet"]
            # ~14% das linhas divergem (falta ou sobra de pallet/caixas).
            sorteio = rng.random()
            if sorteio < 0.09:  # falta
                pallets_recebidos = max(0, pallets_esperados - rng.randint(1, 2))
                caixas_recebidas = max(
                    0, caixas_esperadas - rng.randint(1, produto["caixas_por_pallet"]))
            elif sorteio < 0.14:  # sobra
                pallets_recebidos = pallets_esperados + 1
                caixas_recebidas = caixas_esperadas + rng.randint(
                    1, produto["caixas_por_pallet"])
            else:
                pallets_recebidos = pallets_esperados
                caixas_recebidas = caixas_esperadas
            divergente = (pallets_recebidos != pallets_esperados
                          or caixas_recebidas != caixas_esperadas)
            custo = round(pallets_recebidos * rng.uniform(38, 95)
                          + rng.uniform(120, 480), 2)
            linhas.append({
                "id_linha": id_linha,
                "id_visita": id_visita,
                "data_prevista": data_prevista.isoformat(),
                "data_recebimento": data_recebimento.isoformat(),
                "id_fornecedor": fornecedor[0],
                "id_sku": produto["id_sku"],
                "id_transportadora": transportadora[0],
                "id_centro": centro[0],
                "pallets_esperados": pallets_esperados,
                "pallets_recebidos": pallets_recebidos,
                "caixas_esperadas": caixas_esperadas,
                "caixas_recebidas": caixas_recebidas,
                "custo_frete_brl": f"{custo:.2f}",
                "tempo_conferencia_min": rng.randint(8, 65),
                "status_conferencia": "Divergente" if divergente else "Conforme",
            })
    return linhas


def escrever_csv(nome: str, linhas: list[dict]) -> None:
    with open(DADOS / nome, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas)


def escrever_xlsx(tabelas: dict[str, list[dict]]) -> bool:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
        from openpyxl.utils import get_column_letter
    except ImportError:
        return False
    wb = Workbook()
    wb.remove(wb.active)
    for nome, linhas in tabelas.items():
        ws = wb.create_sheet(nome[:31])
        cabecalho = list(linhas[0].keys())
        ws.append(cabecalho)
        for celula in ws[1]:
            celula.font = Font(bold=True)
        for linha in linhas:
            ws.append([linha[c] for c in cabecalho])
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(cabecalho))}{len(linhas) + 1}"
        for i, coluna in enumerate(cabecalho, start=1):
            ws.column_dimensions[get_column_letter(i)].width = max(13, len(coluna) + 3)
    wb.save(DADOS / "painel-recebimento-dados.xlsx")
    return True


def main() -> None:
    DADOS.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    produtos = dim_produto(rng)
    tabelas = {
        "fato_recebimentos": fato(rng, produtos),
        "dim_data": dim_data(),
        "dim_fornecedor": [
            {"id_fornecedor": f[0], "fornecedor": f[1], "segmento": f[2]}
            for f in FORNECEDORES
        ],
        "dim_produto": produtos,
        "dim_transportadora": [
            {"id_transportadora": t[0], "transportadora": t[1]}
            for t in TRANSPORTADORAS
        ],
        "dim_centro": [
            {"id_centro": c[0], "centro": c[1], "uf": c[2]} for c in CENTROS
        ],
    }
    for nome, linhas in tabelas.items():
        escrever_csv(f"{nome}.csv", linhas)
        print(f"{nome}.csv: {len(linhas)} linhas")
    print("xlsx:", "gerado" if escrever_xlsx(tabelas) else "openpyxl ausente, pulado")

    # KPIs esperados: o que os cartões do Power BI devem mostrar sem filtro.
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from kpis import calcular_kpis, kpis_por_mes

    esperado = {"geral_sem_filtro": calcular_kpis(), "por_mes_recebimento": kpis_por_mes()}
    with open(DADOS / "kpis-esperados.json", "w", encoding="utf-8") as f:
        json.dump(esperado, f, indent=2, ensure_ascii=False)
    print(json.dumps(esperado["geral_sem_filtro"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
