"""Testes dos KPIs: Python (src/kpis.py) espelhando as medidas DAX.

Rodar da raiz do projeto:  python3 -m unittest discover -s tests -v
Só biblioteca padrão (unittest), sem pytest/pandas.
"""
import csv
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from kpis import calcular_kpis, carregar_fato, divergente, kpis_por_mes  # noqa: E402


def linha(**kw):
    base = {
        "id_visita": "V0001", "id_sku": "SKU-001", "id_fornecedor": "F01",
        "pallets_esperados": 10, "pallets_recebidos": 10,
        "caixas_esperadas": 100, "caixas_recebidas": 100,
        "custo_frete_brl": 1000.0, "tempo_conferencia_min": 30,
    }
    from datetime import date
    base["data_prevista"] = date(2026, 3, 10)
    base["data_recebimento"] = date(2026, 3, 10)
    base.update(kw)
    return base


class TestRegrasDaxEmPython(unittest.TestCase):
    def test_linha_conforme_nao_diverge(self):
        self.assertFalse(divergente(linha()))

    def test_divergencia_so_caixas_conta(self):
        # DAX [Linhas Divergentes]: pallets OU caixas diferentes
        self.assertTrue(divergente(linha(caixas_recebidas=99)))

    def test_abs_nao_cancela_falta_com_sobra(self):
        # -2 numa linha e +2 noutra: líquida 0, absoluta 4 (ponto central do DAX)
        linhas = [linha(pallets_recebidos=8), linha(pallets_recebidos=12)]
        k = calcular_kpis(linhas)
        self.assertEqual(k["divergencia_pallets_liquida"], 0)
        self.assertEqual(k["pallets_divergentes_abs"], 4)
        self.assertEqual(k["taxa_divergencia_pallets_pct"], 20.0)

    def test_no_prazo_inclui_antecipado_e_no_dia(self):
        from datetime import date
        linhas = [
            linha(data_recebimento=date(2026, 3, 9)),   # antecipado: no prazo
            linha(data_recebimento=date(2026, 3, 10)),  # no dia: no prazo
            linha(data_recebimento=date(2026, 3, 11)),  # atrasado
        ]
        k = calcular_kpis(linhas)
        self.assertEqual(k["pct_no_prazo"], 66.67)
        self.assertEqual(k["atraso_medio_dias"], 0.0)

    def test_custo_por_pallet_usa_recebidos(self):
        k = calcular_kpis([linha(pallets_recebidos=8, custo_frete_brl=800.0)])
        self.assertEqual(k["custo_por_pallet_recebido_brl"], 100.0)

    def test_visitas_conta_distintas_nao_linhas(self):
        # Mesma visita, SKUs diferentes = 1 visita, 2 linhas (DISTINCTCOUNT no DAX)
        linhas = [linha(id_sku="SKU-001"), linha(id_sku="SKU-002")]
        k = calcular_kpis(linhas)
        self.assertEqual(k["total_visitas"], 1)
        self.assertEqual(k["total_linhas_sku"], 2)


class TestDatasetFicticio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.linhas = carregar_fato()
        cls.kpis = calcular_kpis(cls.linhas)
        cls.esperado = json.loads(
            (RAIZ / "dados" / "kpis-esperados.json").read_text(encoding="utf-8"))

    def test_kpis_batem_com_json_esperado(self):
        self.assertEqual(self.kpis, self.esperado["geral_sem_filtro"])

    def test_kpis_por_mes_batem_com_json(self):
        self.assertEqual(kpis_por_mes(self.linhas),
                         self.esperado["por_mes_recebimento"])

    def test_meses_somam_o_total(self):
        por_mes = kpis_por_mes(self.linhas)
        self.assertEqual(sum(m["total_linhas_sku"] for m in por_mes.values()),
                         self.kpis["total_linhas_sku"])
        self.assertEqual(sum(m["pallets_recebidos"] for m in por_mes.values()),
                         self.kpis["pallets_recebidos"])

    def test_status_conferencia_consistente_com_regra(self):
        for r in self.linhas:
            esperado = "Divergente" if divergente(r) else "Conforme"
            self.assertEqual(r["status_conferencia"], esperado)

    def test_chaves_estrangeiras_existem_nas_dimensoes(self):
        def chaves(arquivo, coluna):
            with open(RAIZ / "dados" / arquivo, newline="", encoding="utf-8") as f:
                return {linha_csv[coluna] for linha_csv in csv.DictReader(f)}
        fornecedores = chaves("dim_fornecedor.csv", "id_fornecedor")
        skus = chaves("dim_produto.csv", "id_sku")
        transportadoras = chaves("dim_transportadora.csv", "id_transportadora")
        centros = chaves("dim_centro.csv", "id_centro")
        datas = chaves("dim_data.csv", "data")
        for r in self.linhas:
            self.assertIn(r["id_fornecedor"], fornecedores)
            self.assertIn(r["id_sku"], skus)
            self.assertIn(r["id_transportadora"], transportadoras)
            self.assertIn(r["id_centro"], centros)
            self.assertIn(r["data_prevista"].isoformat(), datas)
            self.assertIn(r["data_recebimento"].isoformat(), datas)

    def test_sem_valores_negativos_nem_nulos(self):
        for r in self.linhas:
            self.assertGreaterEqual(r["pallets_recebidos"], 0)
            self.assertGreater(r["pallets_esperados"], 0)
            self.assertGreater(r["custo_frete_brl"], 0)
            self.assertTrue(r["id_visita"] and r["id_sku"])

    def test_periodo_um_semestre(self):
        meses = sorted(kpis_por_mes(self.linhas).keys())
        self.assertEqual(meses, [f"2026-0{m}" for m in range(1, 7)])


if __name__ == "__main__":
    unittest.main()
