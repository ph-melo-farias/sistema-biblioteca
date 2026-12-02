from datetime import date, timedelta

from sistema_biblioteca.funcoes_puras import (
    Estatisticas,
    RelatorioMultas,
    filtrar_emprestimos_ativos,
    filtrar_emprestimos_atrasados,
    filtrar_emprestimos_do_usuario,
    filtrar_livros_disponiveis,
    filtrar_livros_por_categoria,
    gerar_estatisticas,
    gerar_relatorio_multas,
    livro_esta_disponivel,
)
from sistema_biblioteca.modelos import Emprestimo, Livro, Usuario

PRAZO_PADRAO_DIAS = 14


class Biblioteca:
    def __init__(self) -> None:
        self._livros: dict[int, Livro] = {}
        self._usuarios: dict[int, Usuario] = {}
        self._emprestimos: dict[int, Emprestimo] = {}
        self._proximo_id_emprestimo = 1

    @property
    def livros(self) -> tuple[Livro, ...]:
        return tuple(self._livros.values())

    @property
    def usuarios(self) -> tuple[Usuario, ...]:
        return tuple(self._usuarios.values())

    @property
    def emprestimos(self) -> tuple[Emprestimo, ...]:
        return tuple(self._emprestimos.values())

    def cadastrar_livro(self, livro: Livro) -> Livro:
        if livro.identificador in self._livros:
            raise ValueError(f"Já existe um livro com o identificador {livro.identificador}.")
        self._livros[livro.identificador] = livro
        return livro

    def cadastrar_usuario(self, usuario: Usuario) -> Usuario:
        if usuario.identificador in self._usuarios:
            raise ValueError(f"Já existe um usuário com o identificador {usuario.identificador}.")
        self._usuarios[usuario.identificador] = usuario
        return usuario

    def buscar_livro(self, livro_id: int) -> Livro:
        if livro_id not in self._livros:
            raise LookupError(f"Livro {livro_id} não encontrado.")
        return self._livros[livro_id]

    def buscar_usuario(self, usuario_id: int) -> Usuario:
        if usuario_id not in self._usuarios:
            raise LookupError(f"Usuário {usuario_id} não encontrado.")
        return self._usuarios[usuario_id]

    def buscar_emprestimo(self, emprestimo_id: int) -> Emprestimo:
        if emprestimo_id not in self._emprestimos:
            raise LookupError(f"Empréstimo {emprestimo_id} não encontrado.")
        return self._emprestimos[emprestimo_id]

    def livro_disponivel(self, livro_id: int) -> bool:
        self.buscar_livro(livro_id)
        return livro_esta_disponivel(self.emprestimos, livro_id)

    def registrar_emprestimo(
        self,
        livro_id: int,
        usuario_id: int,
        data_emprestimo: date,
        prazo_dias: int = PRAZO_PADRAO_DIAS,
    ) -> Emprestimo:
        livro = self.buscar_livro(livro_id)
        usuario = self.buscar_usuario(usuario_id)
        if prazo_dias <= 0:
            raise ValueError("O prazo do empréstimo deve ser maior que zero.")
        if not livro_esta_disponivel(self.emprestimos, livro_id):
            raise ValueError(f"O livro '{livro.titulo}' já está emprestado.")
        emprestimo = Emprestimo(
            identificador=self._proximo_id_emprestimo,
            livro=livro,
            usuario=usuario,
            data_emprestimo=data_emprestimo,
            data_prevista_devolucao=data_emprestimo + timedelta(days=prazo_dias),
        )
        self._emprestimos[emprestimo.identificador] = emprestimo
        self._proximo_id_emprestimo += 1
        return emprestimo

    def registrar_devolucao(self, emprestimo_id: int, data_devolucao: date) -> Emprestimo:
        emprestimo = self.buscar_emprestimo(emprestimo_id)
        if not emprestimo.ativo:
            raise ValueError(f"O empréstimo {emprestimo_id} já foi devolvido.")
        if data_devolucao < emprestimo.data_emprestimo:
            raise ValueError("A data de devolução não pode ser anterior à data do empréstimo.")
        emprestimo_devolvido = emprestimo.com_devolucao(data_devolucao)
        self._emprestimos[emprestimo_id] = emprestimo_devolvido
        return emprestimo_devolvido

    def consultar_livros_por_categoria(self, categoria: str) -> tuple[Livro, ...]:
        return filtrar_livros_por_categoria(self.livros, categoria)

    def consultar_livros_disponiveis(self) -> tuple[Livro, ...]:
        return filtrar_livros_disponiveis(self.livros, self.emprestimos)

    def consultar_emprestimos_ativos(self) -> tuple[Emprestimo, ...]:
        return filtrar_emprestimos_ativos(self.emprestimos)

    def consultar_emprestimos_atrasados(self, data_referencia: date) -> tuple[Emprestimo, ...]:
        return filtrar_emprestimos_atrasados(self.emprestimos, data_referencia)

    def consultar_emprestimos_do_usuario(self, usuario_id: int) -> tuple[Emprestimo, ...]:
        self.buscar_usuario(usuario_id)
        return filtrar_emprestimos_do_usuario(self.emprestimos, usuario_id)

    def gerar_relatorio_multas(self, data_referencia: date) -> RelatorioMultas:
        return gerar_relatorio_multas(self.emprestimos, data_referencia)

    def gerar_estatisticas(self, data_referencia: date) -> Estatisticas:
        return gerar_estatisticas(self.livros, self.emprestimos, data_referencia)
