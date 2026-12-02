# Sistema de Gerenciamento de Biblioteca

Projeto final da disciplina **Paradigmas de Linguagens de Programação**, que une **Programação Orientada a Objetos (POO)** e **Programação Funcional (PF)**.

- **Aluno:** Pedro Henrique Melo Farias
- **Linguagem:** Python 3.9 ou superior, sem bibliotecas externas
- **Armazenamento:** em memória, sem banco de dados

## Como executar

Na pasta raiz do projeto, onde fica o `main.py`:

```bash
python main.py
```

O programa monta uma biblioteca de exemplo e mostra, em sequência: o acervo, os livros filtrados por categoria, os livros disponíveis, os empréstimos, os empréstimos atrasados, o relatório de multas, as estatísticas, as regras de negócio em ação, a imutabilidade e a comparação entre os paradigmas. A data de referência usada é 02/12/2026.

## Como executar os testes

```bash
python -m unittest -v
```

São 43 testes automatizados, escritos com `unittest`, que já vem com o Python.

## Estrutura

```
sistema-biblioteca/
├── main.py                       demonstração do sistema
├── sistema_biblioteca/
│   ├── modelos.py                classes Livro, Usuario e Emprestimo (imutáveis)
│   ├── funcoes_puras.py          filtros, cálculo de multa, relatório e estatísticas
│   ├── biblioteca.py             classe Biblioteca (gerencia o estado)
│   └── comparacao.py             relatório de multas imperativo x funcional
└── tests/                        testes automatizados
```

## Modelagem orientada a objetos

| Classe | Atributos | Responsabilidade |
|---|---|---|
| `Livro` | identificador, titulo, autor, categoria | Representar um exemplar do acervo |
| `Usuario` | identificador, nome, matricula | Representar uma pessoa cadastrada |
| `Emprestimo` | identificador, livro, usuario, data_emprestimo, data_prevista_devolucao, data_devolucao | Representar a retirada de um livro. A propriedade `ativo` indica se ainda não foi devolvido, e `com_devolucao()` retorna um **novo** empréstimo com a data de devolução preenchida |
| `Biblioteca` | `_livros`, `_usuarios`, `_emprestimos`, `_proximo_id_emprestimo` | Cadastrar e consultar livros e usuários, registrar empréstimos e devoluções e fornecer relatórios e estatísticas |

**Relacionamentos:**
- Um `Usuario` pode ter vários `Emprestimo`; cada `Emprestimo` tem exatamente um `Usuario` e um `Livro`.
- A `Biblioteca` agrega os livros, os usuários e os empréstimos.

**Encapsulamento:**
- `Livro`, `Usuario` e `Emprestimo` são `dataclass(frozen=True)`: seus atributos podem ser lidos, mas não alterados.
- Na `Biblioteca`, os dicionários internos são privados (prefixo `_`). As propriedades `livros`, `usuarios` e `emprestimos` devolvem **tuplas**, que são cópias somente leitura, então o estado só muda pelos métodos da própria classe.

## Regras de negócio implementadas

1. Um usuário pode ter vários empréstimos, e cada empréstimo tem um único usuário e um único livro.
2. Um livro não pode estar emprestado para duas pessoas ao mesmo tempo (`registrar_emprestimo` lança `ValueError`).
3. Cada livro é um exemplar único.
4. A devolução registra a data e libera o livro para novos empréstimos.
5. Um empréstimo está atrasado quando está ativo e a data de referência já passou da data prevista.
6. A multa é de R$ 2,00 por dia de atraso. Empréstimos sem atraso não geram multa.
7. O relatório de multas considera apenas os empréstimos ativos e atrasados, a partir de uma data de referência recebida como parâmetro.
8. Validações extras: identificadores duplicados, livro ou usuário inexistente, devolução repetida, devolução com data anterior ao empréstimo e prazo menor ou igual a zero.

O prazo padrão de empréstimo é de 14 dias.

## Programação funcional

Todas as funções de `funcoes_puras.py` são **puras**: o resultado depende apenas dos parâmetros, elas não alteram o que recebem e não têm efeitos colaterais (não imprimem nada, não leem a data do sistema e não mudam variáveis globais).

| Requisito | Função | Operação |
|---|---|---|
| 5.1 Filtragem de livros | `filtrar_livros_por_categoria` | `filter` |
| 5.2 Cálculo de multas | `calcular_multa` | função pura |
| 5.3 Empréstimos atrasados | `filtrar_emprestimos_atrasados` | `filter` |
| 5.4 Relatório de multas | `gerar_relatorio_multas` | `filter` → `map` → `reduce` |
| 5.5 Livros por categoria | `contar_livros_por_categoria` | `reduce` |
| 5.5 Empréstimos por usuário | `contar_emprestimos_por_usuario` | `reduce` |
| 5.5 Empréstimos ativos | `contar_emprestimos_ativos` | `reduce` |
| 5.5 Empréstimos em atraso | `contar_emprestimos_atrasados` | `filter` |
| 5.5 Valor total das multas | `gerar_estatisticas` → `total_multas` | `reduce` (pelo relatório) |

### Fluxo do relatório de multas

```
Biblioteca.emprestimos  (impuro: lê o estado interno e devolve uma tupla)
        │
        ▼
filtrar_emprestimos_atrasados   filter  → só os empréstimos ativos e atrasados
        │
        ▼
criar_item_multa                map     → ItemMulta (dias de atraso e valor)
        │
        ▼
somar_valores_multas            reduce  → total em reais
        │
        ▼
RelatorioMultas (imutável)  →  main.py formata e imprime (impuro: print)
```

### Imutabilidade

- As entidades são `frozen`: tentar mudar um atributo gera `FrozenInstanceError`.
- A devolução **não altera** o empréstimo. `com_devolucao()` cria um novo objeto com `dataclasses.replace`, e a `Biblioteca` troca o registro antigo pelo novo.
- Os filtros devolvem novas tuplas e nunca mexem na coleção recebida.
- Nas contagens com `reduce`, cada passo cria um novo dicionário (`{**contagem, chave: valor}`), e o resultado final é entregue como `MappingProxyType`, que é somente leitura.
- `ItemMulta`, `RelatorioMultas` e `Estatisticas` também são imutáveis.

### Separação entre código puro e impuro

- **Puro:** todo o módulo `funcoes_puras.py`, `Emprestimo.com_devolucao` e as funções `formatar_*` do `main.py`.
- **Impuro:** os métodos da `Biblioteca` que alteram o estado (`cadastrar_livro`, `cadastrar_usuario`, `registrar_emprestimo`, `registrar_devolucao`) e as funções que imprimem na tela (`imprimir_titulo`, `imprimir_linhas`, `main`).

Os métodos de consulta da `Biblioteca` apenas leem o estado e repassam os dados às funções puras.

## Comparação entre paradigmas

O módulo `comparacao.py` implementa o relatório de multas de duas formas:

- `gerar_relatorio_multas_imperativo`: usa `for`, `if`, uma lista que vai sendo preenchida com `append` e um acumulador `total +=`.
- `gerar_relatorio_multas_funcional`: usa `filter`, `map` e `reduce`, sem variáveis mutáveis.

Os testes em `tests/test_comparacao.py` confirmam que as duas versões produzem o mesmo resultado para as mesmas entradas, em várias datas de referência.
