from datetime import date

from sistema_biblioteca.modelos import Emprestimo, Livro, Usuario

DATA_REFERENCIA = date(2026, 12, 2)

LIVRO_PYTHON = Livro(1, "Python Fluente", "Luciano Ramalho", "Programação")
LIVRO_IA = Livro(2, "Inteligência Artificial", "Russell e Norvig", "Inteligência Artificial")
LIVRO_ALGORITMOS = Livro(3, "Entendendo Algoritmos", "Aditya Bhargava", "Algoritmos")
LIVRO_CODIGO = Livro(4, "Código Limpo", "Robert C. Martin", "Programação")

USUARIO_ANA = Usuario(1, "Ana Souza", "2023001")
USUARIO_BRUNO = Usuario(2, "Bruno Lima", "2023002")

LIVROS = (LIVRO_PYTHON, LIVRO_IA, LIVRO_ALGORITMOS, LIVRO_CODIGO)

EMPRESTIMO_ATRASADO_10_DIAS = Emprestimo(1, LIVRO_PYTHON, USUARIO_ANA, date(2026, 11, 8), date(2026, 11, 22))
EMPRESTIMO_ATRASADO_3_DIAS = Emprestimo(2, LIVRO_IA, USUARIO_BRUNO, date(2026, 11, 15), date(2026, 11, 29))
EMPRESTIMO_NO_PRAZO = Emprestimo(3, LIVRO_ALGORITMOS, USUARIO_ANA, date(2026, 11, 30), date(2026, 12, 14))
EMPRESTIMO_DEVOLVIDO_COM_ATRASO = Emprestimo(
    4, LIVRO_CODIGO, USUARIO_BRUNO, date(2026, 10, 1), date(2026, 10, 15), date(2026, 10, 30)
)

EMPRESTIMOS = (
    EMPRESTIMO_ATRASADO_10_DIAS,
    EMPRESTIMO_ATRASADO_3_DIAS,
    EMPRESTIMO_NO_PRAZO,
    EMPRESTIMO_DEVOLVIDO_COM_ATRASO,
)
