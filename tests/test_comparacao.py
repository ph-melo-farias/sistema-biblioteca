import unittest
from datetime import date

from sistema_biblioteca.comparacao import (
    gerar_relatorio_multas_funcional,
    gerar_relatorio_multas_imperativo,
)
from tests.dados import DATA_REFERENCIA, EMPRESTIMO_NO_PRAZO, EMPRESTIMOS


class TestComparacaoEntreParadigmas(unittest.TestCase):
    def test_versoes_produzem_o_mesmo_relatorio(self):
        self.assertEqual(
            gerar_relatorio_multas_imperativo(EMPRESTIMOS, DATA_REFERENCIA),
            gerar_relatorio_multas_funcional(EMPRESTIMOS, DATA_REFERENCIA),
        )

    def test_versoes_coincidem_em_varias_datas(self):
        for data in (date(2026, 11, 1), date(2026, 11, 25), date(2026, 12, 31)):
            self.assertEqual(
                gerar_relatorio_multas_imperativo(EMPRESTIMOS, data),
                gerar_relatorio_multas_funcional(EMPRESTIMOS, data),
            )

    def test_versoes_coincidem_sem_atrasos(self):
        imperativo = gerar_relatorio_multas_imperativo((EMPRESTIMO_NO_PRAZO,), DATA_REFERENCIA)
        funcional = gerar_relatorio_multas_funcional((EMPRESTIMO_NO_PRAZO,), DATA_REFERENCIA)
        self.assertEqual(imperativo, funcional)
        self.assertEqual(funcional.total, 0.0)


if __name__ == "__main__":
    unittest.main()
