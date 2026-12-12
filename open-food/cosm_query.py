import requests

# Base URL for Open Beauty Facts API (cosmetics focused)
url = "https://world.openbeautyfacts.org/cgi/search.pl"

# Parameters for the search
params = {
    "search_terms": "occitane",
    "search_simple": 1,
    "action": "process",
    "json": 1,
    "fields": "code,product_name,labels_tags,brands,product_type,quantity,additives_n,ingredients_text_with_allergens,nutriments,nova_groups,nova_groups_tags,nova_groups_markers,last_edit_dates_tags,url",
    "page_size": 50,
    "page": 1
}

response = requests.get(url, params=params, headers={"User-Agent": "datasource-drafts/1.0 (personal research)"})
data = response.json()
products = data["products"]

for prod in products:
    print('')
    print("\033[31m" + '===========================================')
    print('')
    sorted_prod = sorted(prod.items(), key=lambda item: item[0])
    for key, value in sorted_prod:
            print("\033[34m" + str(key) + "\033[0m" + "  :  " + "\033[32m" + str(value))
