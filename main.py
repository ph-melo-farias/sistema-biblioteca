from dataclasses import FrozenInstanceError
from datetime import date
from typing import Iterable, Mapping

from sistema_biblioteca.biblioteca import Biblioteca
from sistema_biblioteca.comparacao import (
    gerar_relatorio_multas_funcional,
    gerar_relatorio_multas_imperativo,
)
from sistema_biblioteca.funcoes_puras import (
    Estatisticas,
    RelatorioMultas,
    filtrar_livros_por_categoria,
)
from sistema_biblioteca.modelos import Emprestimo, Livro, Usuario

DATA_REFERENCIA = date(2026, 12, 2)


def formatar_moeda(valor: float) -> str:
    return f"R$ {valor:.2f}".replace(".", ",")


def formatar_data(data: date) -> str:
    return data.strftime("%d/%m/%Y")


def formatar_livro(livro: Livro) -> str:
    return f"[{livro.identificador}] {livro.titulo} - {livro.autor} ({livro.categoria})"


def formatar_emprestimo(emprestimo: Emprestimo) -> str:
    situacao = "ativo" if emprestimo.ativo else f"devolvido em {formatar_data(emprestimo.data_devolucao)}"
    return (
        f"#{emprestimo.identificador} {emprestimo.livro.titulo} -> {emprestimo.usuario.nome} | "
        f"retirada {formatar_data(emprestimo.data_emprestimo)} | "
        f"prevista {formatar_data(emprestimo.data_prevista_devolucao)} | {situacao}"
    )


def formatar_contagem(contagem: Mapping[str, int]) -> tuple[str, ...]:
    return tuple(map(lambda par: f"   {par[0]}: {par[1]}", contagem.items()))


def formatar_relatorio(relatorio: RelatorioMultas) -> tuple[str, ...]:
    linhas_itens = tuple(
        map(
            lambda item: (
                f"   Empréstimo #{item.emprestimo_id} | {item.titulo_livro} | {item.nome_usuario} | "
                f"{item.dias_atraso} dia(s) de atraso | {formatar_moeda(item.valor)}"
            ),
            relatorio.itens,
        )
    )
    return (
        f"Data de referência: {formatar_data(relatorio.data_referencia)}",
        *linhas_itens,
        f"   Total: {formatar_moeda(relatorio.total)}",
    )


def formatar_estatisticas(estatisticas: Estatisticas) -> tuple[str, ...]:
    return (
        "Livros por categoria:",
        *formatar_contagem(estatisticas.livros_por_categoria),
        "Empréstimos por usuário:",
        *formatar_contagem(estatisticas.emprestimos_por_usuario),
        f"Empréstimos ativos: {estatisticas.emprestimos_ativos}",
        f"Empréstimos ativos em atraso: {estatisticas.emprestimos_atrasados}",
        f"Valor total das multas: {formatar_moeda(estatisticas.total_multas)}",
    )


def imprimir_titulo(titulo: str) -> None:
    print()
    print("=" * 70)
    print(titulo)
    print("=" * 70)


def imprimir_linhas(linhas: Iterable[str]) -> None:
    for linha in linhas:
        print(linha)


def montar_biblioteca() -> Biblioteca:
    biblioteca = Biblioteca()
    livros = (
        Livro(1, "Código Limpo", "Robert C. Martin", "Programação"),
        Livro(2, "Inteligência Artificial", "Stuart Russell e Peter Norvig", "Inteligência Artificial"),
        Livro(3, "Algoritmos: Teoria e Prática", "Thomas H. Cormen", "Algoritmos"),
        Livro(4, "Entendendo Algoritmos", "Aditya Bhargava", "Algoritmos"),
        Livro(5, "Python Fluente", "Luciano Ramalho", "Programação"),
        Livro(6, "Mãos à Obra: Aprendizado de Máquina", "Aurélien Géron", "Inteligência Artificial"),
    )
    usuarios = (
        Usuario(1, "Ana Souza", "2023001"),
        Usuario(2, "Bruno Lima", "2023002"),
        Usuario(3, "Carla Mendes", "2023003"),
    )
    for livro in livros:
        biblioteca.cadastrar_livro(livro)
    for usuario in usuarios:
        biblioteca.cadastrar_usuario(usuario)
    return biblioteca


def registrar_movimentacoes(biblioteca: Biblioteca) -> None:
    biblioteca.registrar_emprestimo(1, 1, date(2026, 11, 1))
    biblioteca.registrar_emprestimo(2, 2, date(2026, 11, 10))
    biblioteca.registrar_emprestimo(3, 1, date(2026, 11, 25))
    emprestimo_devolvido = biblioteca.registrar_emprestimo(4, 3, date(2026, 10, 20))
    biblioteca.registrar_devolucao(emprestimo_devolvido.identificador, date(2026, 11, 10))
    biblioteca.registrar_emprestimo(4, 2, date(2026, 11, 20))


def demonstrar_regras(biblioteca: Biblioteca) -> None:
    imprimir_titulo("REGRAS DE NEGÓCIO")
    try:
        biblioteca.registrar_emprestimo(1, 3, DATA_REFERENCIA)
    except ValueError as erro:
        print(f"Empréstimo recusado: {erro}")
    try:
        biblioteca.registrar_devolucao(4, DATA_REFERENCIA)
    except ValueError as erro:
        print(f"Devolução recusada: {erro}")
    print(f"Livro 4 foi devolvido pela Carla e emprestado ao Bruno; disponível agora? {biblioteca.livro_disponivel(4)}")
    print(f"Livro 5 disponível? {biblioteca.livro_disponivel(5)}")


def demonstrar_imutabilidade(biblioteca: Biblioteca) -> None:
    imprimir_titulo("IMUTABILIDADE")
    livros_originais = biblioteca.livros
    filtrados = filtrar_livros_por_categoria(livros_originais, "Algoritmos")
    print(f"Livros originais: {len(livros_originais)} | filtrados: {len(filtrados)}")
    print(f"Coleção original preservada? {livros_originais == biblioteca.livros}")
    try:
        livros_originais[0].titulo = "Outro título"
    except FrozenInstanceError:
        print("Tentativa de alterar um Livro bloqueada: os objetos são imutáveis.")


def demonstrar_comparacao(biblioteca: Biblioteca) -> None:
    imprimir_titulo("COMPARAÇÃO ENTRE PARADIGMAS")
    imperativo = gerar_relatorio_multas_imperativo(biblioteca.emprestimos, DATA_REFERENCIA)
    funcional = gerar_relatorio_multas_funcional(biblioteca.emprestimos, DATA_REFERENCIA)
    print(f"Total imperativo: {formatar_moeda(imperativo.total)}")
    print(f"Total funcional:  {formatar_moeda(funcional.total)}")
    print(f"Resultados equivalentes? {imperativo == funcional}")


def main() -> None:
    biblioteca = montar_biblioteca()
    registrar_movimentacoes(biblioteca)

    imprimir_titulo("ACERVO")
    imprimir_linhas(map(formatar_livro, biblioteca.livros))

    imprimir_titulo("LIVROS DA CATEGORIA 'INTELIGÊNCIA ARTIFICIAL'")
    imprimir_linhas(map(formatar_livro, biblioteca.consultar_livros_por_categoria("Inteligência Artificial")))

    imprimir_titulo("LIVROS DISPONÍVEIS")
    imprimir_linhas(map(formatar_livro, biblioteca.consultar_livros_disponiveis()))

    imprimir_titulo("EMPRÉSTIMOS")
    imprimir_linhas(map(formatar_emprestimo, biblioteca.emprestimos))

    imprimir_titulo(f"EMPRÉSTIMOS ATRASADOS EM {formatar_data(DATA_REFERENCIA)}")
    imprimir_linhas(map(formatar_emprestimo, biblioteca.consultar_emprestimos_atrasados(DATA_REFERENCIA)))

    imprimir_titulo("RELATÓRIO DE MULTAS")
    imprimir_linhas(formatar_relatorio(biblioteca.gerar_relatorio_multas(DATA_REFERENCIA)))

    imprimir_titulo("ESTATÍSTICAS")
    imprimir_linhas(formatar_estatisticas(biblioteca.gerar_estatisticas(DATA_REFERENCIA)))

    demonstrar_regras(biblioteca)
    demonstrar_imutabilidade(biblioteca)
    demonstrar_comparacao(biblioteca)


if __name__ == "__main__":
    main()
