import openfoodfacts

# User-Agent is mandatory
api = openfoodfacts.API(user_agent="jp-food-app/1.0", country="jp")

# Get product
results = api.product.text_search('calpis') #("pocari")
json_result = results['products'][0]

# Writing result
with open("sample2.json", "w") as outfile:
    outfile.write(str(json_result))

# Show values
for key, value in json_result.items():
    if key in ['nutrient_levels', 'nutriments', 'allergens', 'categories', 'code', 'countries',
               'food_groups', 'known_ingredients_n', 'nutriscore_grade', 'nutrition_data_per',
               'packaging', 'product_name_ja', 'product_name', 'quantity', 'url']:
        print("\033[34m" + str(key) + "\033[0m" + "  :  " + "\033[32m" + str(value))
        if key == 'nutriments':
            sugar = str(value['carbohydrates_100g'])
            print("\033[96m" + 'carbohydrates_100g: ' + sugar)
