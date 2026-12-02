from datetime import date
from typing import Iterable

from sistema_biblioteca.funcoes_puras import (
    MULTA_DIARIA,
    ItemMulta,
    RelatorioMultas,
    gerar_relatorio_multas,
)
from sistema_biblioteca.modelos import Emprestimo


def gerar_relatorio_multas_imperativo(emprestimos: Iterable[Emprestimo], data_referencia: date) -> RelatorioMultas:
    itens = []
    total = 0.0
    for emprestimo in emprestimos:
        if emprestimo.data_devolucao is None and data_referencia > emprestimo.data_prevista_devolucao:
            dias_atraso = (data_referencia - emprestimo.data_prevista_devolucao).days
            valor = dias_atraso * MULTA_DIARIA
            itens.append(
                ItemMulta(
                    emprestimo_id=emprestimo.identificador,
                    titulo_livro=emprestimo.livro.titulo,
                    nome_usuario=emprestimo.usuario.nome,
                    dias_atraso=dias_atraso,
                    valor=valor,
                )
            )
            total += valor
    return RelatorioMultas(data_referencia=data_referencia, itens=tuple(itens), total=total)


def gerar_relatorio_multas_funcional(emprestimos: Iterable[Emprestimo], data_referencia: date) -> RelatorioMultas:
    return gerar_relatorio_multas(emprestimos, data_referencia)
