"""Cálculo dos KPIs em Python, espelhando as medidas DAX de dax/medidas.dax.

Cada função aqui tem uma medida DAX equivalente com o mesmo nome de negócio.
Os testes em tests/test_kpis.py conferem se os dois lados contam a mesma coisa
sobre o mesmo dataset fictício. Só biblioteca padrão.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"


def _ler_csv(nome: str) -> list[dict]:
    with open(DADOS / nome, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def carregar_fato() -> list[dict]:
    linhas = _ler_csv("fato_recebimentos.csv")
    for r in linhas:
        r["pallets_esperados"] = int(r["pallets_esperados"])
        r["pallets_recebidos"] = int(r["pallets_recebidos"])
        r["caixas_esperadas"] = int(r["caixas_esperadas"])
        r["caixas_recebidas"] = int(r["caixas_recebidas"])
        r["custo_frete_brl"] = float(r["custo_frete_brl"])
        r["tempo_conferencia_min"] = int(r["tempo_conferencia_min"])
        r["data_prevista"] = date.fromisoformat(r["data_prevista"])
        r["data_recebimento"] = date.fromisoformat(r["data_recebimento"])
    return linhas


def divergente(r: dict) -> bool:
    """DAX: [Linhas Divergentes] conta linhas com pallets recebidos <> esperados
    OU caixas recebidas <> esperadas."""
    return (
        r["pallets_recebidos"] != r["pallets_esperados"]
        or r["caixas_recebidas"] != r["caixas_esperadas"]
    )


def no_prazo(r: dict) -> bool:
    """DAX: [% No Prazo] = linhas com data_recebimento <= data_prevista / total."""
    return r["data_recebimento"] <= r["data_prevista"]


def atraso_dias(r: dict) -> int:
    """DAX: coluna calculada Atraso Dias = DATEDIFF(data_prevista, data_recebimento, DAY)."""
    return (r["data_recebimento"] - r["data_prevista"]).days


def calcular_kpis(linhas: list[dict] | None = None) -> dict:
    if linhas is None:
        linhas = carregar_fato()
    total_linhas = len(linhas)
    pallets_esperados = sum(r["pallets_esperados"] for r in linhas)
    pallets_recebidos = sum(r["pallets_recebidos"] for r in linhas)
    divergencia_pallets = pallets_recebidos - pallets_esperados
    # DAX [Pallets Divergentes (abs)]: SUMX linha a linha de ABS(recebidos - esperados).
    # Não é ABS do total: faltas e sobras não se cancelam.
    pallets_divergentes_abs = sum(
        abs(r["pallets_recebidos"] - r["pallets_esperados"]) for r in linhas
    )
    linhas_divergentes = sum(1 for r in linhas if divergente(r))
    linhas_no_prazo = sum(1 for r in linhas if no_prazo(r))
    custo_total = round(sum(r["custo_frete_brl"] for r in linhas), 2)

    return {
        "total_visitas": len({r["id_visita"] for r in linhas}),
        "total_linhas_sku": total_linhas,
        "pallets_esperados": pallets_esperados,
        "pallets_recebidos": pallets_recebidos,
        "divergencia_pallets_liquida": divergencia_pallets,
        "pallets_divergentes_abs": pallets_divergentes_abs,
        "taxa_divergencia_pallets_pct": round(
            100 * pallets_divergentes_abs / pallets_esperados, 2
        ) if pallets_esperados else 0.0,
        "linhas_divergentes": linhas_divergentes,
        "pct_linhas_divergentes": round(100 * linhas_divergentes / total_linhas, 2)
        if total_linhas else 0.0,
        "pct_no_prazo": round(100 * linhas_no_prazo / total_linhas, 2)
        if total_linhas else 0.0,
        "atraso_medio_dias": round(sum(atraso_dias(r) for r in linhas) / total_linhas, 2)
        if total_linhas else 0.0,
        "tempo_medio_conferencia_min": round(
            sum(r["tempo_conferencia_min"] for r in linhas) / total_linhas, 2
        ) if total_linhas else 0.0,
        "custo_frete_total_brl": custo_total,
        "custo_por_pallet_recebido_brl": round(custo_total / pallets_recebidos, 2)
        if pallets_recebidos else 0.0,
        "skus_distintos": len({r["id_sku"] for r in linhas}),
        "fornecedores_ativos": len({r["id_fornecedor"] for r in linhas}),
    }


def kpis_por_mes(linhas: list[dict] | None = None) -> dict[str, dict]:
    """Equivalente a usar [Total Linhas SKU] etc. com o eixo dim_data[ano_mes]."""
    if linhas is None:
        linhas = carregar_fato()
    por_mes: dict[str, list[dict]] = defaultdict(list)
    for r in linhas:
        chave = r["data_recebimento"].strftime("%Y-%m")
        por_mes[chave].append(r)
    return {mes: calcular_kpis(por_mes[mes]) for mes in sorted(por_mes)}


if __name__ == "__main__":
    import json

    print(json.dumps(calcular_kpis(), indent=2, ensure_ascii=False))
