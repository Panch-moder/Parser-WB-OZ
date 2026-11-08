#OZON functions
from finders import find_json_product
from datetime import datetime

#Get the "/product...897" for the get_page data
def get_product_from_url(url_list):
    url_product_list = []
    for url in url_list:
        start = ".ru"
        end_index = len(url)
        start_index = url.find(start) + len(start)
        url_product_list.append(url[start_index:end_index])
    return url_product_list

#Clean the price out of "\u2009" and "₽"
def clean_oz_price(price):
    price = str(price)
    price = price.replace("\u2009", '')
    price = price.replace("₽", '')
    return int(price)

#Making product

def find_oz_product(json_data, oz_targets):
    price_with_bank = find_json_product(json_data, oz_targets['price_with_bank'])
    price_without_bank = find_json_product(json_data, oz_targets['price_without_bank'])
    original_price = find_json_product(json_data, oz_targets['original_price'])
    product_id = find_json_product(json_data, oz_targets['product_id'])

    # check do they're None? And then choose the form of product's fill
    if price_with_bank is not None and price_without_bank is not None and original_price is not None:
        product = {
                "product_id": product_id,
                "marketplace": "Ozon",
                "name": find_json_product(json_data, oz_targets['name']),
                "availability": "In stock",
                "price_with_bank": clean_oz_price(price_with_bank),
                "price_without_bank": clean_oz_price(price_without_bank),
                "discount": round((clean_oz_price(original_price) - clean_oz_price(price_with_bank)) / clean_oz_price(original_price) * 100, 2),
                "original_price": clean_oz_price(original_price),
                "dest": "",
                "brand": find_json_product(json_data, oz_targets['brand']),
                "feedbacks": find_json_product(json_data, oz_targets['feedbacks']),
                "rating": find_json_product(json_data, oz_targets['rating']),
                "totalQuantity": '',
                "stocks": '',
                "supplier": find_json_product(json_data, oz_targets['supplier']),
                "supplierRating": find_json_product(json_data, oz_targets['supplierRating']),
                "date": datetime.now()
        }
        return product, product_id
    else:
        print("OZON: The item is out of stock", product_id)
        return None, None


