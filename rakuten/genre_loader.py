import requests
import sys
genre_id = sys.argv[1]
url_g = 'https://app.rakuten.co.jp/services/api/IchibaGenre/Search/20120723'
g = requests.get(url_g, params={'applicationId': 0,
                                'genreId': genre_id})
resp_g = g.json()
print(resp_g)
