from get_urls import parse_sitemap, send_to_db

# After refactoring and testing code, we can feed our database
brand = 'loccitane'
country = 'japan'
url = 'https://jp.loccitane.com/sitemap_0.xml'
send_to_db(parse_sitemap(brand, country, url,["loc"]),brand)

