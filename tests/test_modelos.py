import unittest
from dataclasses import FrozenInstanceError
from datetime import date

from tests.dados import EMPRESTIMO_ATRASADO_10_DIAS, LIVRO_PYTHON


class TestModelos(unittest.TestCase):
    def test_livro_nao_pode_ser_alterado(self):
        with self.assertRaises(FrozenInstanceError):
            LIVRO_PYTHON.titulo = "Outro"

    def test_emprestimo_sem_devolucao_esta_ativo(self):
        self.assertTrue(EMPRESTIMO_ATRASADO_10_DIAS.ativo)

    def test_com_devolucao_cria_novo_objeto_sem_alterar_original(self):
        devolvido = EMPRESTIMO_ATRASADO_10_DIAS.com_devolucao(date(2026, 12, 1))
        self.assertFalse(devolvido.ativo)
        self.assertEqual(devolvido.data_devolucao, date(2026, 12, 1))
        self.assertTrue(EMPRESTIMO_ATRASADO_10_DIAS.ativo)
        self.assertIsNot(devolvido, EMPRESTIMO_ATRASADO_10_DIAS)


if __name__ == "__main__":
    unittest.main()
