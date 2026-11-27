
import requests 
from bs4 import BeautifulSoup 

def get_catalogue_products():
    url = "https://books.toscrape.com/"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")
    product_cards = soup.select("article.product_pod")

    catalogue_products = []
    for card in product_cards:
        title_element = card.select_one("h3 a")
        price_element = card.select_one(".price_color")
        product_name = title_element["title"]
        product_price = price_element.get_text(strip=True)

        catalogue_product ={"name": product_name, "price":product_price}
        catalogue_products.append(catalogue_product)

    return catalogue_products




