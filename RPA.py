import re
from decimal import Decimal
from typing import TypedDict
from urllib.parse import urljoin
from playwright.sync_api import Page, Locator

# Estrutura de retorno exigida
class BookData(TypedDict):
    url: str
    name: str
    rating: int
    price: Decimal
    in_stock: bool

# 1. Classe de Dados (O Livro)
class Livro:
    def __init__(self, nome: str, rating_raw: str, price_raw: str, stock_raw: str, rel_url: str, current_page_url: str):
        self.nome = nome
        self.rating = self._analise_da_classificacao(rating_raw)
        self.preco = self._extrair_preco(price_raw)
        self.in_stock = "in stock" in stock_raw.lower()
        self.url = urljoin(current_page_url, rel_url)

    @staticmethod
    def _analise_da_classificacao(classificacao: str) -> int:
        text = classificacao.lower()
        if "one" in text: return 1
        elif "two" in text: return 2
        elif "three" in text: return 3
        elif "four" in text: return 4
        elif "five" in text: return 5
        return 0

    @staticmethod
    def _extrair_preco(preco: str) -> Decimal:
        match = re.search(r"[\d\.]+", preco)
        if match:
            return Decimal(match.group(0))
        return Decimal("0.00")

    def to_dict(self) -> BookData:
        return {
            "url": self.url,
            "name": self.nome,
            "rating": self.rating,
            "price": self.preco,
            "in_stock": self.in_stock,
        }

# 2. Buscador de Livros
class BuscadorDeLivros:
    def __init__(self, page: Page, categoria: str | None, max_books: int):
        self.page = page
        self.categoria = categoria
        self.max_books = max_books
        self.livros_coletados = []

    def executar_busca(self):
        if self.max_books <= 0:
            return []

        self.page.goto("https://books.toscrape.com/")

        # Busca por categoria
        if self.categoria is not None:
            self.page.wait_for_selector(".side_categories")
            category_links = self.page.locator(".side_categories ul li ul li a").all()
            
            categoria_encontrada = False
            for link in category_links:
                if link.inner_text().strip().lower() == self.categoria.lower():
                    link.click()
                    categoria_encontrada = True
                    break
            
            if not categoria_encontrada:
                return []

        # Loop de raspagem
        while len(self.livros_coletados) < self.max_books:
            self.page.wait_for_selector("article.product_pod")
            cards = self.page.locator("article.product_pod").all()

            for card in cards:
                if len(self.livros_coletados) >= self.max_books:
                    break

                a_tag = card.locator("h3 a")
                nome = a_tag.get_attribute("title") or a_tag.inner_text().strip()
                rel_url = a_tag.get_attribute("href") or ""
                rating_raw = card.locator("p.star-rating").get_attribute("class") or ""
                price_raw = card.locator("p.price_color").inner_text()
                stock_raw = card.locator("p.instock.availability").inner_text()

                livro = Livro(nome, rating_raw, price_raw, stock_raw, rel_url, self.page.url)
                self.livros_coletados.append(livro)

            if len(self.livros_coletados) >= self.max_books:
                break

            next_btn = self.page.locator("li.next a")
            if next_btn.count() > 0:
                next_btn.click()
            else:
                break

        return self.livros_coletados

# 3. Função Principal
def scrape_books(page: Page, category: str | None, max_books: int) -> list[BookData]:
    buscador = BuscadorDeLivros(page, category, max_books)
    livros_objetos = buscador.executar_busca()
    return [livro.to_dict() for livro in livros_objetos]

# 4. Bloco de Execução 
if __name__ == "__main__":
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        page = browser.new_page()

        print("A executar o robô...")
        resultado = scrape_books(page, category="Travel", max_books=3)

        print(f"\nTotal de livros recolhidos: {len(resultado)}\n")
        for item in resultado:
            print(item)

        browser.close()