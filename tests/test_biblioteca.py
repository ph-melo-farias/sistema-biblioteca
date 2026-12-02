import unittest
from datetime import date

from sistema_biblioteca.biblioteca import Biblioteca
from tests.dados import LIVRO_ALGORITMOS, LIVRO_IA, LIVRO_PYTHON, USUARIO_ANA, USUARIO_BRUNO


class TestBiblioteca(unittest.TestCase):
    def setUp(self):
        self.biblioteca = Biblioteca()
        for livro in (LIVRO_PYTHON, LIVRO_IA, LIVRO_ALGORITMOS):
            self.biblioteca.cadastrar_livro(livro)
        for usuario in (USUARIO_ANA, USUARIO_BRUNO):
            self.biblioteca.cadastrar_usuario(usuario)

    def test_cadastra_e_consulta_livros_e_usuarios(self):
        self.assertEqual(self.biblioteca.buscar_livro(1), LIVRO_PYTHON)
        self.assertEqual(self.biblioteca.buscar_usuario(2), USUARIO_BRUNO)
        self.assertEqual(len(self.biblioteca.livros), 3)

    def test_nao_permite_identificador_duplicado(self):
        with self.assertRaises(ValueError):
            self.biblioteca.cadastrar_livro(LIVRO_PYTHON)
        with self.assertRaises(ValueError):
            self.biblioteca.cadastrar_usuario(USUARIO_ANA)

    def test_busca_inexistente_gera_erro(self):
        with self.assertRaises(LookupError):
            self.biblioteca.buscar_livro(99)
        with self.assertRaises(LookupError):
            self.biblioteca.buscar_usuario(99)

    def test_registra_emprestimo_com_prazo_padrao(self):
        emprestimo = self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
        self.assertEqual(emprestimo.data_prevista_devolucao, date(2026, 11, 15))
        self.assertTrue(emprestimo.ativo)
        self.assertFalse(self.biblioteca.livro_disponivel(1))

    def test_livro_nao_pode_ser_emprestado_duas_vezes(self):
        self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
        with self.assertRaises(ValueError):
            self.biblioteca.registrar_emprestimo(1, 2, date(2026, 11, 2))

    def test_usuario_pode_ter_varios_emprestimos(self):
        self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
        self.biblioteca.registrar_emprestimo(2, 1, date(2026, 11, 1))
        self.assertEqual(len(self.biblioteca.consultar_emprestimos_do_usuario(1)), 2)

    def test_devolucao_registra_data_e_libera_livro(self):
        emprestimo = self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
        devolvido = self.biblioteca.registrar_devolucao(emprestimo.identificador, date(2026, 11, 10))
        self.assertEqual(devolvido.data_devolucao, date(2026, 11, 10))
        self.assertTrue(self.biblioteca.livro_disponivel(1))
        novo = self.biblioteca.registrar_emprestimo(1, 2, date(2026, 11, 11))
        self.assertTrue(novo.ativo)

    def test_nao_permite_devolver_duas_vezes(self):
        emprestimo = self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
        self.biblioteca.registrar_devolucao(emprestimo.identificador, date(2026, 11, 10))
        with self.assertRaises(ValueError):
            self.biblioteca.registrar_devolucao(emprestimo.identificador, date(2026, 11, 11))

    def test_nao_permite_devolucao_antes_do_emprestimo(self):
        emprestimo = self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 10))
        with self.assertRaises(ValueError):
            self.biblioteca.registrar_devolucao(emprestimo.identificador, date(2026, 11, 1))

    def test_colecoes_expostas_nao_alteram_estado_interno(self):
        livros = self.biblioteca.livros
        self.assertIsInstance(livros, tuple)
        with self.assertRaises(AttributeError):
            livros.append(LIVRO_PYTHON)

    def test_relatorio_considera_apenas_ativos_atrasados(self):
        atrasado = self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
        devolvido = self.biblioteca.registrar_emprestimo(2, 2, date(2026, 11, 1))
        self.biblioteca.registrar_devolucao(devolvido.identificador, date(2026, 11, 30))
        self.biblioteca.registrar_emprestimo(3, 2, date(2026, 11, 28))
        relatorio = self.biblioteca.gerar_relatorio_multas(date(2026, 12, 2))
        self.assertEqual(tuple(map(lambda item: item.emprestimo_id, relatorio.itens)), (atrasado.identificador,))
        self.assertEqual(relatorio.total, 34.0)

    def test_estatisticas_da_biblioteca(self):
        self.biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
        self.biblioteca.registrar_emprestimo(2, 2, date(2026, 11, 28))
        estatisticas = self.biblioteca.gerar_estatisticas(date(2026, 12, 2))
        self.assertEqual(estatisticas.emprestimos_ativos, 2)
        self.assertEqual(estatisticas.emprestimos_atrasados, 1)
        self.assertEqual(estatisticas.total_multas, 34.0)


if __name__ == "__main__":
    unittest.main()
