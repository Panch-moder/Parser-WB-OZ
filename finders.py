import json

def find_json_product(json_data, target_list):
    for target in target_list:
        try:
            result = json_data

            for key in target:
                if isinstance(result, str):
                    result = json.loads(result)
                result = result[key]

            return result

        except (KeyError, IndexError, TypeError):
            continue
    return None

def find_html_product(soup, target_list):
    for target in target_list:
        result = soup.select_one(target)
        if result is not None:
            return result.text
    return None