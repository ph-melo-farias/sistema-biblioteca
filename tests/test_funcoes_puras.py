import unittest
from datetime import date

from sistema_biblioteca.funcoes_puras import (
    calcular_dias_atraso,
    calcular_multa,
    contar_emprestimos_ativos,
    contar_emprestimos_atrasados,
    contar_emprestimos_por_usuario,
    contar_livros_por_categoria,
    esta_atrasado,
    filtrar_emprestimos_atrasados,
    filtrar_livros_disponiveis,
    filtrar_livros_por_categoria,
    gerar_estatisticas,
    gerar_relatorio_multas,
    livro_esta_disponivel,
)
from tests.dados import (
    DATA_REFERENCIA,
    EMPRESTIMO_ATRASADO_3_DIAS,
    EMPRESTIMO_ATRASADO_10_DIAS,
    EMPRESTIMO_DEVOLVIDO_COM_ATRASO,
    EMPRESTIMO_NO_PRAZO,
    EMPRESTIMOS,
    LIVRO_ALGORITMOS,
    LIVRO_CODIGO,
    LIVRO_PYTHON,
    LIVROS,
)


class TestFiltragemDeLivros(unittest.TestCase):
    def test_retorna_apenas_livros_da_categoria(self):
        resultado = filtrar_livros_por_categoria(LIVROS, "Programação")
        self.assertEqual(resultado, (LIVRO_PYTHON, LIVRO_CODIGO))

    def test_categoria_inexistente_retorna_tupla_vazia(self):
        self.assertEqual(filtrar_livros_por_categoria(LIVROS, "Física"), ())

    def test_nao_altera_a_colecao_original(self):
        livros = list(LIVROS)
        copia = list(livros)
        filtrar_livros_por_categoria(livros, "Programação")
        self.assertEqual(livros, copia)


class TestCalculoDeMulta(unittest.TestCase):
    def test_multiplica_dias_pelo_valor_diario(self):
        self.assertEqual(calcular_multa(5, 2.0), 10.0)

    def test_sem_atraso_nao_gera_multa(self):
        self.assertEqual(calcular_multa(0, 2.0), 0.0)

    def test_dias_negativos_nao_geram_multa(self):
        self.assertEqual(calcular_multa(-3, 2.0), 0.0)

    def test_mesmas_entradas_produzem_mesma_saida(self):
        self.assertEqual(calcular_multa(7, 2.0), calcular_multa(7, 2.0))


class TestAtrasos(unittest.TestCase):
    def test_calcula_dias_de_atraso(self):
        self.assertEqual(calcular_dias_atraso(EMPRESTIMO_ATRASADO_10_DIAS, DATA_REFERENCIA), 10)

    def test_emprestimo_no_prazo_tem_zero_dias(self):
        self.assertEqual(calcular_dias_atraso(EMPRESTIMO_NO_PRAZO, DATA_REFERENCIA), 0)

    def test_emprestimo_devolvido_nao_esta_atrasado(self):
        self.assertFalse(esta_atrasado(EMPRESTIMO_DEVOLVIDO_COM_ATRASO, DATA_REFERENCIA))

    def test_no_dia_previsto_nao_esta_atrasado(self):
        self.assertFalse(esta_atrasado(EMPRESTIMO_ATRASADO_10_DIAS, date(2026, 11, 22)))

    def test_seleciona_apenas_ativos_atrasados(self):
        resultado = filtrar_emprestimos_atrasados(EMPRESTIMOS, DATA_REFERENCIA)
        self.assertEqual(resultado, (EMPRESTIMO_ATRASADO_10_DIAS, EMPRESTIMO_ATRASADO_3_DIAS))


class TestDisponibilidade(unittest.TestCase):
    def test_livro_com_emprestimo_ativo_nao_esta_disponivel(self):
        self.assertFalse(livro_esta_disponivel(EMPRESTIMOS, LIVRO_PYTHON.identificador))

    def test_livro_devolvido_esta_disponivel(self):
        self.assertTrue(livro_esta_disponivel(EMPRESTIMOS, LIVRO_CODIGO.identificador))

    def test_filtra_livros_disponiveis(self):
        self.assertEqual(filtrar_livros_disponiveis(LIVROS, EMPRESTIMOS), (LIVRO_CODIGO,))


class TestRelatorioDeMultas(unittest.TestCase):
    def test_gera_itens_e_total(self):
        relatorio = gerar_relatorio_multas(EMPRESTIMOS, DATA_REFERENCIA)
        self.assertEqual(len(relatorio.itens), 2)
        self.assertEqual(relatorio.itens[0].valor, 20.0)
        self.assertEqual(relatorio.itens[1].valor, 6.0)
        self.assertEqual(relatorio.total, 26.0)

    def test_sem_atrasos_total_zero(self):
        relatorio = gerar_relatorio_multas((EMPRESTIMO_NO_PRAZO,), DATA_REFERENCIA)
        self.assertEqual(relatorio.itens, ())
        self.assertEqual(relatorio.total, 0.0)

    def test_nao_altera_os_emprestimos_originais(self):
        emprestimos = list(EMPRESTIMOS)
        copia = list(emprestimos)
        gerar_relatorio_multas(emprestimos, DATA_REFERENCIA)
        self.assertEqual(emprestimos, copia)

    def test_data_de_referencia_diferente_muda_o_resultado(self):
        relatorio = gerar_relatorio_multas(EMPRESTIMOS, date(2026, 11, 25))
        self.assertEqual(relatorio.total, 6.0)


class TestEstatisticas(unittest.TestCase):
    def test_conta_livros_por_categoria(self):
        contagem = contar_livros_por_categoria(LIVROS)
        self.assertEqual(dict(contagem), {"Programação": 2, "Inteligência Artificial": 1, "Algoritmos": 1})

    def test_contagem_retornada_e_somente_leitura(self):
        contagem = contar_livros_por_categoria(LIVROS)
        with self.assertRaises(TypeError):
            contagem["Programação"] = 99

    def test_conta_emprestimos_por_usuario(self):
        contagem = contar_emprestimos_por_usuario(EMPRESTIMOS)
        self.assertEqual(dict(contagem), {"Ana Souza (2023001)": 2, "Bruno Lima (2023002)": 2})

    def test_conta_emprestimos_ativos(self):
        self.assertEqual(contar_emprestimos_ativos(EMPRESTIMOS), 3)

    def test_conta_emprestimos_atrasados(self):
        self.assertEqual(contar_emprestimos_atrasados(EMPRESTIMOS, DATA_REFERENCIA), 2)

    def test_gera_estatisticas_completas(self):
        estatisticas = gerar_estatisticas(LIVROS, EMPRESTIMOS, DATA_REFERENCIA)
        self.assertEqual(estatisticas.emprestimos_ativos, 3)
        self.assertEqual(estatisticas.emprestimos_atrasados, 2)
        self.assertEqual(estatisticas.total_multas, 26.0)
        self.assertEqual(estatisticas.livros_por_categoria["Algoritmos"], 1)
        self.assertIn(LIVRO_ALGORITMOS, LIVROS)


if __name__ == "__main__":
    unittest.main()
