from get_urls import parse_sitemap, send_to_db

# After refactoring and testing code, we can feed our database
brand = 'jomalone'
country = 'japan'
url = 'https://www.jomalone.jp/sitemap.xml'
send_to_db(parse_sitemap(brand, country, url,["loc"]),brand)

