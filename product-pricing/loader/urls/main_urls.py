from get_urls import parse_sitemap, send_to_db

# After refactoring and testing code, we can feed our database
brand = 'dior beauty'
country = 'japan'
url = 'https://www.dior.com/ja_jp/beauty/sitemap.xml'
send_to_db(parse_sitemap(brand, country, url,["loc"]),brand)

