from get_urls import parse_sitemap, send_to_db

# After refactoring and testing code, we can feed our database
brand = 'chanel'
country = 'japan'
url = 'https://www.chanel.com/jp/sitemap.xml'
send_to_db(parse_sitemap(brand, country, url,["loc"]),brand)

