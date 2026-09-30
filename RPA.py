import re                                         # Importa o módulo de expressões regulares para manipulação de strings
from decimal import Decimal                       # Importa a classe Decimal para manipulação precisa de números decimais
from typing import TypedDict                      # Importa TypedDict para criar tipos de dicionário com chaves e valores específicos
from urllib.parse import urljoin                  # Importa a função urljoin para criar URLs absolutas a partir de URLs relativas
from playwright.sync_api import Page, Locator     # Importa as classes Page e Locator do Playwright para interagir com páginas web e localizar elementos na página

# Estrutura de retorno exigida
class BookData(TypedDict):
    url: str
    name: str
    rating: int
    price: Decimal
    in_stock: bool

# Terminado a definição da estrutura de retorno BookData

# 1. Classe de Dados (O Livro)
class Livro:
    """ Classe que representa um livro coletado do site "Books to Scrape". """
    def __init__(self, nome: str, rating_raw: str, price_raw: str, stock_raw: str, rel_url: str, current_page_url: str):   # Inicializa a classe Livro com os dados coletados do site, incluindo nome, classificação, preço, disponibilidade em estoque, URL relativa e URL da página atual.
        self.nome = nome                                            # Atribui o nome do livro ao atributo self.nome.     
        self.rating = self._analise_da_classificacao(rating_raw)    # Converte a classificação textual em um valor numérico usando o método _analise_da_classificacao.
        self.preco = self._extrair_preco(price_raw)                 # Extrai o valor numérico do preço, ignorando o símbolo da moeda, usando o método _extrair_preco.
        self.in_stock = "in stock" in stock_raw.lower()             # Verifica se o livro está em estoque, convertendo a string de disponibilidade para minúsculas e verificando se contém a frase "in stock".
        self.url = urljoin(current_page_url, rel_url)               # Constrói a URL do livro a partir da URL da página atual e da URL relativa do livro usando a função urljoin.

    @staticmethod                                                   # Converte a classificação textual em um valor numérico
    def _analise_da_classificacao(classificacao: str) -> int:       # Converte a classificação textual em um valor numérico
        text = classificacao.lower()                                # Converte a classificação para minúsculas
        if "one" in text: return 1
        elif "two" in text: return 2
        elif "three" in text: return 3
        elif "four" in text: return 4
        elif "five" in text: return 5
        return 0

    @staticmethod                                           # Extrai o valor numérico do preço, ignorando o símbolo da moeda
    def _extrair_preco(preco: str) -> Decimal:              # Extrai o valor numérico do preço, ignorando o símbolo da moeda
        match = re.search(r"[\d\.]+", preco)                # Usa expressão regular para encontrar o valor numérico no preço
        if match:
            return Decimal(match.group(0))
        return Decimal("0.00")

    def to_dict(self) -> BookData:                         # Converte o objeto Livro em um dicionário do tipo BookData
        return {
            "url": self.url,
            "name": self.nome,
            "rating": self.rating,
            "price": self.preco,
            "in_stock": self.in_stock,
        }

# Terminado a classe Livro

# 2. Buscador de Livros
class BuscadorDeLivros:                                   
    """
    Classe responsável por buscar livros no site "Books to Scrape" com base em uma categoria e um número máximo de livros a serem coletados. """

    def __init__(self, page: Page, categoria: str | None, max_books: int):   # Inicializa a classe com a página do navegador, a categoria desejada e o número máximo de livros a serem coletados.
        self.page = page
        self.categoria = categoria
        self.max_books = max_books
        self.livros_coletados = []

    def executar_busca(self):                                                # Executa a busca de livros com base na categoria e no número máximo de livros especificados.
        if self.max_books <= 0:
            return []

        self.page.goto("https://books.toscrape.com/")

        # Busca por categoria
        if self.categoria is not None:                                      # Se uma categoria for especificada, a função procura por ela na lista de categorias disponíveis no site e clica no link correspondente.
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
        while len(self.livros_coletados) < self.max_books:                  # Enquanto o número de livros coletados for menor que o máximo especificado, a função coleta os dados dos livros na página atual e verifica se há uma próxima página para continuar a coleta.
            self.page.wait_for_selector("article.product_pod")              # Aguarda até que os elementos de livro estejam presentes na página antes de prosseguir com a coleta de dados.
            cards = self.page.locator("article.product_pod").all()          # Coleta todos os elementos de livro na página atual.

            for card in cards:                                              # Para cada cartão de livro encontrado na página, a função extrai os dados relevantes (nome, URL relativa, classificação, preço e disponibilidade em estoque) e cria um objeto Livro com esses dados. O objeto é então adicionado à lista de livros coletados.
                if len(self.livros_coletados) >= self.max_books:            # Se o número de livros coletados atingir o máximo especificado, a função interrompe a coleta e retorna a lista de livros coletados.
                    break

                a_tag = card.locator("h3 a")                                                   # Localiza o elemento <a> dentro do cartão de livro, que contém o nome e a URL relativa do livro.
                nome = a_tag.get_attribute("title") or a_tag.inner_text().strip()              # Obtém o nome do livro a partir do atributo "title" do elemento <a> ou, se não estiver presente, a partir do texto interno do elemento, removendo espaços em branco desnecessários.
                rel_url = a_tag.get_attribute("href") or ""                                    # Obtém a URL relativa do livro a partir do atributo "href" do elemento <a>. Se o atributo não estiver presente, retorna uma string vazia.
                rating_raw = card.locator("p.star-rating").get_attribute("class") or ""        # Obtém a classificação do livro a partir da classe do elemento <p> que contém a classificação em estrelas. Se o atributo não estiver presente, retorna uma string vazia.
                price_raw = card.locator("p.price_color").inner_text()                         # Obtém o preço do livro a partir do texto interno do elemento <p> que contém o preço. Se o elemento não estiver presente, retorna uma string vazia.
                stock_raw = card.locator("p.instock.availability").inner_text()                # Obtém a disponibilidade em estoque do livro a partir do texto interno do elemento <p> que contém a informação de estoque. Se o elemento não estiver presente, retorna uma string vazia.

                livro = Livro(nome, rating_raw, price_raw, stock_raw, rel_url, self.page.url)  # Cria um objeto Livro com os dados coletados e a URL da página atual.
                self.livros_coletados.append(livro)                                            # Adiciona o objeto Livro à lista de livros coletados.

            if len(self.livros_coletados) >= self.max_books:                                   # Se o número de livros coletados atingir o máximo especificado, a função interrompe a coleta e retorna a lista de livros coletados.
                break

            next_btn = self.page.locator("li.next a")                                          # Localiza o botão "Next" na página para verificar se há uma próxima página de resultados. Se o botão estiver presente, a função clica nele para carregar a próxima página e continuar a coleta de dados. Se o botão não estiver presente, a função interrompe a coleta e retorna a lista de livros coletados.
            if next_btn.count() > 0:                                                           # Se o botão "Next" estiver presente na página, a função clica nele para carregar a próxima página de resultados e continuar a coleta de dados.
                next_btn.click()                                                               # Clica no botão "Next" para carregar a próxima página de resultados.
            else:
                break

        return self.livros_coletados                                         # Retorna a lista de livros coletados após a conclusão da busca, contendo objetos Livro com os dados relevantes de cada livro encontrado no site "Books to Scrape".

## Terminada a classe BuscadorDeLivros

# 3. Função Principal
def scrape_books(page: Page, category: str | None, max_books: int) -> list[BookData]:         # Função principal que inicia o processo de raspagem de livros com base na categoria e no número máximo de livros especificados. A função cria uma instância da classe BuscadorDeLivros, executa a busca e retorna uma lista de dicionários do tipo BookData contendo os dados dos livros coletados.
    buscador = BuscadorDeLivros(page, category, max_books)                                    # Cria uma instância da classe BuscadorDeLivros com a página do navegador, a categoria desejada e o número máximo de livros a serem coletados.
    livros_objetos = buscador.executar_busca()                                                # Executa a busca de livros e armazena os objetos Livro coletados na lista livros_objetos.
    return [livro.to_dict() for livro in livros_objetos]                                      # Converte cada objeto Livro na lista livros_objetos em um dicionário do tipo BookData usando o método to_dict() e retorna a lista de dicionários resultante.

# 4. Bloco de Execução 
if __name__ == "__main__":                                                                    # Bloco de execução principal do script, que é executado quando o arquivo é executado diretamente. Ele inicia o Playwright, abre um navegador, solicita a categoria desejada ao usuário, executa a raspagem de livros e exibe os resultados coletados.  
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:                                                              # Inicia o Playwright em modo síncrono, permitindo a interação com páginas web de forma síncrona.
        browser = p.chromium.launch(headless=False, slow_mo=500)                              # Lança um navegador Chromium em modo não headless (visível) com um atraso de 500 milissegundos entre as ações para facilitar a visualização do processo de raspagem.
        page = browser.new_page()                                                             # Cria uma nova página no navegador para realizar a raspagem de livros.

        print("A executar o robô...")
        categoria_pedida = input("Qual categoria vc quer?")                                   # Solicita ao usuário que insira a categoria desejada para a raspagem de livros. A entrada do usuário é armazenada na variável categoria_pedida.

        resultado = scrape_books(page, category=categoria_pedida, max_books=1000)              # Executa a função scrape_books com a página do navegador, a categoria especificada pelo usuário e um limite máximo de 20 livros a serem coletados. O resultado é armazenado na variável resultado, que contém uma lista de dicionários do tipo BookData com os dados dos livros coletados.

        print(f"\nTotal de livros recolhidos: {len(resultado)}\n")
        for item in resultado:
            print(item)

        browser.close()