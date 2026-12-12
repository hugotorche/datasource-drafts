# Getting product details from Rakuten JP 
# API doc: https://webservice.rakuten.co.jp/documentation/ichiba-item-search
# App: https://webservice.rakuten.co.jp/app/list
# Git: https://github.com/DisneyAladdin/RakutenAPI/blob/master/r_api.py
# Rakuten: https://search.rakuten.co.jp/search/mall/%E3%83%AD%E3%82%AF%E3%82%B7%E3%82%BF%E3%83%B3/

import os
import sys
import requests
import pandas as pd
from time import sleep
from datetime import datetime
import psycopg2

# The RDS instance has been deleted. Values stay in the environment, never in the file.
db_connection = {
    'user': os.environ['RDS_USER'],
    'password': os.environ['RDS_PASSWORD'],
    'host': os.environ['RDS_HOST'],
    'port': os.environ.get('RDS_PORT', '5432'),
    'database': os.environ['RDS_DATABASE'],
}

conn = psycopg2.connect(
    dbname=db_connection['database'],
    user=db_connection['user'],
    password=db_connection['password'],
    host=db_connection['host'],
    port=db_connection['port']
)

cur = conn.cursor()

# Init variables
counter = 0
brand = sys.argv[1]
pages = int(sys.argv[2]) + 1
current_date = datetime.today().strftime('%Y%m%d')
PURPLE = '\033[35m'
RED = '\033[31m'
CYAN = '\033[36m'
OKBLUE = '\033[94m'
OKGREEN = '\033[92m'
WARNING = '\033[93m'
FAIL = '\033[91m'
ENDC = '\033[0m'

# First call for total view
url = 'https://app.rakuten.co.jp/services/api/IchibaItem/Search/20220601'
payload = {'applicationId': os.environ['RAKUTEN_APPLICATION_ID'],
           'hits': 30,
           'keyword': brand, # Brands can be lowercase english or japanese
           'page': 1,
           'postageFlag': 1
           }
r = requests.get(url, params=payload)
resp = r.json()

print("Item count:", resp['count'])
total = int(resp['count'])
Max = int(total/30 + 1)
print('Page count:', Max)

if Max > 100:
    Max = 100
    print('More than 100 pages (3000 items).')
    print('Run the search by category.')
    sleep(3)
print('-'*40)
sleep(1)

df_rows = []

# Loop through the pages 
for page_number in range(1, pages):
    url = 'https://app.rakuten.co.jp/services/api/IchibaItem/Search/20220601'
    payload = {'applicationId': os.environ['RAKUTEN_APPLICATION_ID'],
           'hits': 30,
           'keyword': brand,
           'page': page_number,
           'postageFlag': 1
           }
    r = requests.get(url, params=payload)
    resp = r.json()

    for entry in resp['Items']:
        counter = counter + 1
        item = entry['Item']

        # Terminal status display
        print('No. ' + PURPLE + str(counter) + ENDC)
        print('Name: ' + OKGREEN + str(item['itemName']) + ENDC)
        print('Price: ' + CYAN + '¥' + str(item['itemPrice']) + ENDC)
        print('URL:', item['itemUrl'])
        print('Shop:', item['shopName'])
        print('-'*40)

        # Get genres from csv loading 
        df_genres = pd.read_csv('genres_map.csv')
        df_genres['GENRE_ID'] = df_genres['GENRE_ID'].astype(int)
        print('Genre id:', item['genreId'])
        print('Genre name:', str(df_genres.loc[df_genres['GENRE_ID'] == int(item['genreId']),'GENRE_NAME'].values[0]))
        
        # Append row data to df 
        d = {
            'SOURCE': 'RAKUTEN ICHIBA',
            'BRAND': str(brand).upper(),
            'ITEM_CODE': str(item['itemCode']),
            'ITEM_NAME': str(item['itemName']),
            'PRICE': int(item['itemPrice']),
            'ITEM_URL': str(item['itemUrl']),
            'SHOP_NAME': str(item['shopName']),
            'SHOP_URL': str(item['shopUrl']),
            'GENRE_ID': str(item['genreId']),
            'GENRE_NAME': str(df_genres.loc[df_genres['GENRE_ID'] == int(item['genreId']),'GENRE_NAME'].values[0]),
            'GIFT_FLAG': str(item['giftFlag']),
            'REVIEW_AVERAGE': float(item['reviewAverage']),
            'REVIEW_COUNT': int(item['reviewCount'])
        }
        df_rows.append(d)
        sleep(0.1)

# Archive data
df = pd.DataFrame(data = df_rows, columns=['SOURCE', 'BRAND', 'ITEM_CODE', 'ITEM_NAME', 'PRICE', 'ITEM_URL',
                           'SHOP_NAME', 'SHOP_URL', 'GENRE_ID', 'GENRE_NAME', 'GIFT_FLAG',
                           'REVIEW_AVERAGE', 'REVIEW_COUNT'])
df.to_csv(f'{current_date} - {brand}.csv', index=False)

# Define the SQL query with placeholders
query = """
INSERT INTO public.f_rakuten ("SOURCE", "BRAND", "ITEM_CODE", "ITEM_NAME", "PRICE", "ITEM_URL", "SHOP_NAME", "SHOP_URL", "GENRE_ID", "GENRE_NAME", "GIFT_FLAG", "REVIEW_AVERAGE", "REVIEW_COUNT")
VALUES (%(SOURCE)s, %(BRAND)s, %(ITEM_CODE)s, %(ITEM_NAME)s, %(PRICE)s, %(ITEM_URL)s, %(SHOP_NAME)s, %(SHOP_URL)s, %(GENRE_ID)s, %(GENRE_NAME)s, %(GIFT_FLAG)s, %(REVIEW_AVERAGE)s, %(REVIEW_COUNT)s)
ON CONFLICT ("ITEM_CODE")
DO UPDATE SET
    "SOURCE" = EXCLUDED."SOURCE",
    "BRAND" = EXCLUDED."BRAND",
    "ITEM_NAME" = EXCLUDED."ITEM_NAME",
    "PRICE" = EXCLUDED."PRICE",
    "ITEM_URL" = EXCLUDED."ITEM_URL",
    "SHOP_NAME" = EXCLUDED."SHOP_NAME",
    "SHOP_URL" = EXCLUDED."SHOP_URL",
    "GENRE_ID" = EXCLUDED."GENRE_ID",
    "GENRE_NAME" = EXCLUDED."GENRE_NAME",
    "GIFT_FLAG" = EXCLUDED."GIFT_FLAG",
    "REVIEW_AVERAGE" = EXCLUDED."REVIEW_AVERAGE",
    "REVIEW_COUNT" = EXCLUDED."REVIEW_COUNT";
"""

# Iterate through the data and execute the query for each item
for item in df_rows:
    cur.execute(query, item)

# Commit the changes and close the connection
conn.commit()
cur.close()
conn.close()

print(f'Data has been sent to the PostgreSQL table!')
