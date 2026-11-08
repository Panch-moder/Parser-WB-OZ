#WB functions
from finders import find_json_product
from finders import find_html_product
from datetime import datetime

#Clean the price out of "\xa0" and "₽"
def clean_wb_price_with_bank(price_with_bank):
    if price_with_bank is not None:
        price_with_bank = price_with_bank.replace("\xa0", '')
        price_with_bank = price_with_bank.replace("₽", '')
        return int(price_with_bank)
    else:
        return None

#Making product

def find_wb_product(json_data, soup, wb_targets):
    totalQuantity = find_json_product(json_data, wb_targets['totalQuantity'])
    stocks = find_json_product(json_data, wb_targets['stocks'])
    product_id = find_json_product(json_data, wb_targets['product_id'])

    # check do they're None? And then choose the form of product's fill
    if totalQuantity not in (None, 0) and stocks not in (None, []):
        price_with_bank = clean_wb_price_with_bank(find_html_product(soup, wb_targets['price_with_bank']))
        product = {
            "product_id": str(product_id),
            "marketplace": "Wildberries",
            "name": find_json_product(json_data, wb_targets['name']),
            "availability": "In stock",
            "price_with_bank": price_with_bank,
            "price_without_bank": round(find_json_product(json_data, wb_targets['price_without_bank']) / 100),
            "discount": round((round(int(find_json_product(json_data, wb_targets['original_price'])) / 100) - price_with_bank) / round(
                int(find_json_product(json_data, wb_targets['original_price'])) / 100) * 100, 2),
            "original_price": round(find_json_product(json_data, wb_targets['original_price']) / 100),
            "dest": "",
            "brand": find_json_product(json_data, wb_targets['brand']),
            "feedbacks": find_json_product(json_data, wb_targets['feedbacks']),
            "rating": find_json_product(json_data, wb_targets['rating']),
            "totalQuantity": totalQuantity,
            "stocks": stocks,
            "supplier": find_json_product(json_data, wb_targets['supplier']),
            "supplierRating": find_json_product(json_data, wb_targets['supplierRating']),
            "date": datetime.now()
        }
        return product, str(product_id)
    else:
        print("WB: The item is out of stock", product_id)
        return None, None

