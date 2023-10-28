# Getting product details from Rakuten JP 
# API doc: https://webservice.rakuten.co.jp/documentation/ichiba-item-search
# App: https://webservice.rakuten.co.jp/app/list
# Git: https://github.com/DisneyAladdin/RakutenAPI/blob/master/r_api.py
# Rakuten: https://search.rakuten.co.jp/search/mall/%E3%83%AD%E3%82%AF%E3%82%B7%E3%82%BF%E3%83%B3/

import sys
import requests
import pandas as pd
from time import sleep
from datetime import datetime
from sqlalchemy import create_engine, Table
from sqlalchemy.dialects.postgresql import insert

db_connection = {
    'user': 'hugotorche',
    'password': 'REDACTED',
    'host': 'rds.example.invalid',
    'port': '5432',
    'database': 'huto'
}
engine = create_engine(
    f'postgresql+psycopg2://{db_connection["user"]}:{db_connection["password"]}@{db_connection["host"]}:{db_connection["port"]}/{db_connection["database"]}'
)

brand = sys.argv[1]
current_date = datetime.today().strftime('%Y%m%d')

PURPLE = '\033[35m'
RED = '\033[31m'
CYAN = '\033[36m'
OKBLUE = '\033[94m'
OKGREEN = '\033[92m'
WARNING = '\033[93m'
FAIL = '\033[91m'
ENDC = '\033[0m'

counter = 0
url = 'https://app.rakuten.co.jp/services/api/IchibaItem/Search/20220601'
payload = {'applicationId': 0,
           'hits': 30,
           'keyword': brand, # Brands can be lowercase english or japanese
           'page': 1,
           'postageFlag': 1
           }
r = requests.get(url, params=payload)
resp = r.json()

print("【num of item】", resp['count'])
total = int(resp['count'])
Max = int(total/30 + 1)
print('【total page】', Max)

if Max > 100:
    Max = 100
    print('100ページ（3000アイテム）を超えています．')
    print('カテゴリ別に回すことを勧めます.')
    sleep(3)
print('-'*40)
sleep(1)

df_rows = []

# Loop through the pages 
for i in range(1, 2):
    url = 'https://app.rakuten.co.jp/services/api/IchibaItem/Search/20220601'
    payload = {'applicationId': 0,
           'hits': 30,
           'keyword': brand,
           'page': 1,
           'postageFlag': 1
           }
    r = requests.get(url, params=payload)
    resp = r.json()

    for i in resp['Items']:
        counter = counter + 1
        item = i['Item']

        # Terminal status display
        print('【No.】' + PURPLE + str(counter) + ENDC)
        print('【Name】' + OKGREEN + str(item['itemName']) + ENDC)
        print('【Price】' + CYAN + '¥' + str(item['itemPrice']) + ENDC)
        print('【URL】', item['itemUrl'])
        print('【shop】', item['shopName'])
        print('-'*40)

        # Get genres from csv loading 
        df_genres = pd.read_csv('genres_map.csv')
        df_genres['GENRE_ID'] = df_genres['GENRE_ID'].astype(int)
        print('【Genre Id】', item['genreId'])
        print('【Genre Name】', str(df_genres.loc[df_genres['GENRE_ID'] == int(item['genreId']),'GENRE_NAME'].values[0]))
        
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

df = pd.DataFrame(data = df_rows, columns=['SOURCE', 'BRAND', 'ITEM_CODE', 'ITEM_NAME', 'PRICE', 'ITEM_URL',
                           'SHOP_NAME', 'SHOP_URL', 'GENRE_ID', 'GENRE_NAME', 'GIFT_FLAG',
                           'REVIEW_AVERAGE', 'REVIEW_COUNT'])
df.to_csv(f'{current_date} - {brand}.csv', index=False)

# Define an "INSERT ... ON CONFLICT" statement
insert_stmt = insert('public.f_rakuten'.table).values(df)

# Specify that you want to do nothing on conflict (i.e., skip conflicting rows)
on_conflict_stmt = insert_stmt.on_conflict_do_nothing(index_elements=[f_rakuten.c.ITEM_CODE])

# Execute the statement
with engine.begin() as connection:
    connection.execute(on_conflict_stmt)

# to_sql(table_name, engine, if_exists='append', index=False, method='multi', chunksize=1000)

print(f'Data has been sent to the PostgreSQL table: i')
