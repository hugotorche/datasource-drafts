# Getting product details from Rakuten JP 
# API doc: https://webservice.rakuten.co.jp/documentation/ichiba-item-search
# App: https://webservice.rakuten.co.jp/app/list
# Git: https://github.com/DisneyAladdin/RakutenAPI/blob/master/r_api.py
# Rakuten: https://search.rakuten.co.jp/search/mall/%E3%83%AD%E3%82%AF%E3%82%B7%E3%82%BF%E3%83%B3/
import sys
import requests
from time import sleep
PURPLE = '\033[35m'
RED = '\033[31m'
CYAN = '\033[36m'
OKBLUE = '\033[94m'
OKGREEN = '\033[92m'
WARNING = '\033[93m'
FAIL = '\033[91m'
ENDC = '\033[0m'
# args = sys.argv
# shopName = args[1]
counter = 0
url = 'https://app.rakuten.co.jp/services/api/IchibaItem/Search/20220601'
keykey = 'estee lauder'
payload = {'applicationId': 0,
           'hits': 30,
           'keyword': keykey, # ロクシタン
           # 'shopCode': shopName,
           'page': 1,
           'postageFlag': 1
           }
r = requests.get(url, params=payload)
resp = r.json()
# print(resp['Items'][1])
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

a = open(f'{keykey}.csv','w')
a.write('SOURCE,BRAND,ITEM_CODE,ITEM_NAME,PRICE,ITEM_URL,SHOP_NAME,SHOP_URL,GENRE_ID,GIFT_FLAG,REIVEW_AVERAGE,REVIEW_COUNT\n')
# Default..........Max+1
for i in range(1, Max+1):
    url = 'https://app.rakuten.co.jp/services/api/IchibaItem/Search/20220601'
    payload = {'applicationId': 0,
           'hits': 30,
           'keyword': keykey, # ロクシタン
           # 'shopCode': shopName,
           'page': 1,
           'postageFlag': 1
           }
    r = requests.get(url, params=payload)
    resp = r.json()
    for i in resp['Items']:
        counter = counter + 1
        print('【No.】' + PURPLE + str(counter) + ENDC)
        item = i['Item']
        name = item['itemName']
        if len(name) >= 30:
            # 文字列の長さが３５文字以上であれば３５文字以降は省略
            print('【Name】' + OKGREEN + str(name[:30]) + '...' + ENDC)
        else:
            print('【Name】' + OKGREEN + str(item['itemName']) + ENDC)
        print('【Price】' + CYAN + '¥' + str(item['itemPrice']) + ENDC)
        # ポイント分（４倍）を差し引く
        price = int(item['itemPrice'])
        print('【URL】', item['itemUrl'])
        URL = item['itemUrl']
        print('【shop】', item['shopName'])
        text = item['itemCaption']
        # print text
        a.write('RAKUTEN ICHIBA' + ',' + str(keykey).upper() + ',' +
                str(item['itemCode']) + ',' + str(name) + ',' + str(price) + ',' + str(URL) + ',' +
                str(item['shopName']) + ',' + str(item['shopUrl']) + ',' + str(item['genreId']) + ',' +
                str(item['giftFlag']) + ',' + str(item['reviewAverage']) + ',' + str(item['reviewCount']) + '\n')
        print('')
        sleep(0.1)
a.close()
