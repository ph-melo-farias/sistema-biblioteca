from dataclasses import dataclass
from datetime import date
from functools import reduce
from types import MappingProxyType
from typing import Iterable, Mapping

from sistema_biblioteca.modelos import Emprestimo, Livro, Usuario

MULTA_DIARIA = 2.0


@dataclass(frozen=True)
class ItemMulta:
    emprestimo_id: int
    titulo_livro: str
    nome_usuario: str
    dias_atraso: int
    valor: float


@dataclass(frozen=True)
class RelatorioMultas:
    data_referencia: date
    itens: tuple[ItemMulta, ...]
    total: float


@dataclass(frozen=True)
class Estatisticas:
    livros_por_categoria: Mapping[str, int]
    emprestimos_por_usuario: Mapping[str, int]
    emprestimos_ativos: int
    emprestimos_atrasados: int
    total_multas: float


def filtrar_livros_por_categoria(livros: Iterable[Livro], categoria: str) -> tuple[Livro, ...]:
    return tuple(filter(lambda livro: livro.categoria == categoria, livros))


def calcular_multa(dias_atraso: int, valor_diario: float) -> float:
    return max(dias_atraso, 0) * valor_diario


def calcular_dias_atraso(emprestimo: Emprestimo, data_referencia: date) -> int:
    return max((data_referencia - emprestimo.data_prevista_devolucao).days, 0)


def esta_atrasado(emprestimo: Emprestimo, data_referencia: date) -> bool:
    return emprestimo.ativo and data_referencia > emprestimo.data_prevista_devolucao


def filtrar_emprestimos_ativos(emprestimos: Iterable[Emprestimo]) -> tuple[Emprestimo, ...]:
    return tuple(filter(lambda emprestimo: emprestimo.ativo, emprestimos))


def filtrar_emprestimos_atrasados(emprestimos: Iterable[Emprestimo], data_referencia: date) -> tuple[Emprestimo, ...]:
    return tuple(filter(lambda emprestimo: esta_atrasado(emprestimo, data_referencia), emprestimos))


def filtrar_emprestimos_do_usuario(emprestimos: Iterable[Emprestimo], usuario_id: int) -> tuple[Emprestimo, ...]:
    return tuple(filter(lambda emprestimo: emprestimo.usuario.identificador == usuario_id, emprestimos))


def livro_esta_disponivel(emprestimos: Iterable[Emprestimo], livro_id: int) -> bool:
    return not any(
        map(lambda emprestimo: emprestimo.ativo and emprestimo.livro.identificador == livro_id, emprestimos)
    )


def filtrar_livros_disponiveis(livros: Iterable[Livro], emprestimos: Iterable[Emprestimo]) -> tuple[Livro, ...]:
    emprestimos_congelados = tuple(emprestimos)
    return tuple(
        filter(lambda livro: livro_esta_disponivel(emprestimos_congelados, livro.identificador), livros)
    )


def criar_item_multa(emprestimo: Emprestimo, data_referencia: date, valor_diario: float = MULTA_DIARIA) -> ItemMulta:
    dias = calcular_dias_atraso(emprestimo, data_referencia)
    return ItemMulta(
        emprestimo_id=emprestimo.identificador,
        titulo_livro=emprestimo.livro.titulo,
        nome_usuario=emprestimo.usuario.nome,
        dias_atraso=dias,
        valor=calcular_multa(dias, valor_diario),
    )


def somar_valores_multas(itens: Iterable[ItemMulta]) -> float:
    return reduce(lambda acumulado, item: acumulado + item.valor, itens, 0.0)


def gerar_relatorio_multas(emprestimos: Iterable[Emprestimo], data_referencia: date) -> RelatorioMultas:
    atrasados = filtrar_emprestimos_atrasados(emprestimos, data_referencia)
    itens = tuple(map(lambda emprestimo: criar_item_multa(emprestimo, data_referencia), atrasados))
    total = somar_valores_multas(itens)
    return RelatorioMultas(data_referencia=data_referencia, itens=itens, total=total)


def incrementar_contagem(contagem: Mapping[str, int], chave: str) -> dict[str, int]:
    return {**contagem, chave: contagem.get(chave, 0) + 1}


def contar_livros_por_categoria(livros: Iterable[Livro]) -> Mapping[str, int]:
    contagem = reduce(lambda acumulado, livro: incrementar_contagem(acumulado, livro.categoria), livros, {})
    return MappingProxyType(contagem)


def descrever_usuario(usuario: Usuario) -> str:
    return f"{usuario.nome} ({usuario.matricula})"


def contar_emprestimos_por_usuario(emprestimos: Iterable[Emprestimo]) -> Mapping[str, int]:
    contagem = reduce(
        lambda acumulado, emprestimo: incrementar_contagem(acumulado, descrever_usuario(emprestimo.usuario)),
        emprestimos,
        {},
    )
    return MappingProxyType(contagem)


def contar_emprestimos_ativos(emprestimos: Iterable[Emprestimo]) -> int:
    return reduce(lambda total, emprestimo: total + (1 if emprestimo.ativo else 0), emprestimos, 0)


def contar_emprestimos_atrasados(emprestimos: Iterable[Emprestimo], data_referencia: date) -> int:
    return len(filtrar_emprestimos_atrasados(emprestimos, data_referencia))


def gerar_estatisticas(livros: Iterable[Livro], emprestimos: Iterable[Emprestimo], data_referencia: date) -> Estatisticas:
    livros_congelados = tuple(livros)
    emprestimos_congelados = tuple(emprestimos)
    return Estatisticas(
        livros_por_categoria=contar_livros_por_categoria(livros_congelados),
        emprestimos_por_usuario=contar_emprestimos_por_usuario(emprestimos_congelados),
        emprestimos_ativos=contar_emprestimos_ativos(emprestimos_congelados),
        emprestimos_atrasados=contar_emprestimos_atrasados(emprestimos_congelados, data_referencia),
        total_multas=gerar_relatorio_multas(emprestimos_congelados, data_referencia).total,
    )
