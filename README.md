# RPA Book Scraper (Playwright + OOP)

Automated web scraping and RPA script built in Python with **Playwright** to extract book catalog data from [Books to Scrape](https://books.toscrape.com/) by category, handling pagination and structured data output.

## Key Features
- **Object-Oriented Architecture:** Separates data modeling (`Livro`) from browser automation and pagination logic (`BuscadorDeLivros`).
- **Static Typing & Data Integrity:** Uses `TypedDict` (`BookData`), type hints, and `Decimal` for accurate monetary parsing.
- **Regex & URL Normalization:** Extracts numeric prices with regular expressions (`re`) and resolves relative links with `urllib.parse.urljoin`.
- **Automated Pagination & Edge-Case Handling:** Navigates across multiple result pages up to a configurable limit (`max_books`) and handles invalid categories gracefully.

## Tech Stack
- Python 3
- Playwright (`playwright.sync_api`)
- `uv` / `pyproject.toml` for dependency management

## How to Run

1. Install dependencies:
   ```bash
   uv sync
   uv run playwright install chromium

========================================================================================================================================================================================================================
========================================================================================================================================================================================================================

# RPA Buscador de Livros (Playwright + POO)

Script de automação web (RPA) e extração de dados desenvolvido em Python com **Playwright** para coletar informações do catálogo [Books to Scrape](https://books.toscrape.com/) por categoria, com navegação paginada e retorno de dados estruturados.

## Principais Recursos
- **Arquitetura Orientada a Objetos (POO):** Separa a modelagem de dados (`Livro`) da lógica de navegação e coleta (`BuscadorDeLivros`).
- **Tipagem Estática e Precisão:** Utiliza `TypedDict` (`BookData`), type hints e `Decimal` para manipulação precisa de valores monetários.
- **Regex e Normalização de URLs:** Extrai preços numéricos com expressões regulares (`re`) e converte links relativos em URLs absolutas com `urllib.parse.urljoin`.
- **Paginação Automática e Tratamento de Casos de Borda:** Percorre múltiplas páginas de resultados até o limite configurado (`max_books`) e trata categorias inexistentes sem interromper a execução com erro.

## Tecnologias Utilizadas
- Python 3
- Playwright (`playwright.sync_api`)
- `uv` / `pyproject.toml` para gerenciamento de dependências

## Como Executar

1. Instale as dependências:
   ```bash
   uv sync
   uv run playwright install chromium




