import os
import requests
import sys
genre_id = sys.argv[1]
url_g = 'https://app.rakuten.co.jp/services/api/IchibaGenre/Search/20120723'
g = requests.get(url_g, params={'applicationId': os.environ['RAKUTEN_APPLICATION_ID'],
                                'genreId': genre_id})
resp_g = g.json()
print(resp_g)
