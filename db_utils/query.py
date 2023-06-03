import psycopg2
import pandas

# Connect to DB 
with open('/Users/hugotorche/KeyVault/db_pass.txt') as f:
    pwd = f.readlines()[0]

conn = psycopg2.connect(database="DWH",
                        user='hugotorche', password=pwd, 
                        host='localhost', port='5432'
)
conn.autocommit = True
cursor = conn.cursor()
  
  
sql = '''alter table public.f_website_urls
          add column loading_date varchar;'''

sql = '''update public.f_website_urls
          set loading_date = '2023-06-03';'''
  
  
cursor.execute(sql)
  
  
#sql3 = '''SELECT * FROM PUBLIC.F_WEBSITE_URLS;'''
#cursor.execute(sql3)
#for i in cursor.fetchall():
    #print(i)
  
#conn.commit()
#conn.close()