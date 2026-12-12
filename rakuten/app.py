import os
import streamlit as st
import requests
from time import sleep
import pandas as pd
import plotly.graph_objects as go
import io

# buffer to use for excel writer
buffer = io.BytesIO()

# Set page layout
st.set_page_config(layout="wide", page_title="Rakuten Ichiba")
st.title("Rakuten Ichiba")

# Initialization
if "step" not in st.session_state:
    st.session_state["step"] = 0

# Sitebar tuning
with st.sidebar:
    st.header('Rakuten Search API')

    with st.form(key='inputs_form'):
        url = 'https://app.rakuten.co.jp/services/api/IchibaItem/Search/20220601'
        app_input = st.text_input("Application Id", os.environ.get("RAKUTEN_APPLICATION_ID", ""))
        pages_input = st.text_input("Pages", 2)
        brand_input = st.text_input("Brand", 'loccitane,shiseido')
        submit_button = st.form_submit_button(label='Query Data')

        if submit_button:
            st.success('Query Sent!', icon="🔌")
            st.session_state["step"] = 1

if st.session_state["step"] > 0:
    with st.container():
        main_df = pd.DataFrame(data=None,
                               columns=['SOURCE', 'BRAND', 'ITEM_CODE', 'ITEM_NAME', 'PRICE', 'ITEM_URL',
                                        'SHOP_NAME', 'SHOP_URL', 'GENRE_ID', 'GENRE_NAME', 'GIFT_FLAG',
                                        'REVIEW_AVERAGE', 'REVIEW_COUNT'])

        for brand in list(brand_input.split(",")):
            counter = 0
            payload = {'applicationId': app_input,
                       'hits': 30,
                       'keyword': brand,
                       'page': 1,
                       'postageFlag': 1
                        }
            r = requests.get(url, params=payload)
            resp = r.json()
            total = int(resp['count'])
            Max = int(total/30 + 1)
            my_df = []

            for i in range(1, int(pages_input)):
                r = requests.get(url, params=payload)
                resp = r.json()
                for i in resp['Items']:
                    counter = counter + 1
                    item = i['Item']
                    df_genres = pd.read_csv('genres_map.csv')
                    df_genres['GENRE_ID'] = df_genres['GENRE_ID'].astype(int)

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
                        'REVIEW_AVERAGE': str(item['reviewAverage']),
                        'REVIEW_COUNT': str(item['reviewCount'])
                    }
                    my_df.append(d)

                    print('')
                    sleep(0.1)

            df = pd.DataFrame(my_df)
            main_df = pd.concat([main_df, df])

        st.dataframe(main_df, height=600)

        # download button 2 to download dataframe as xlsx
        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            # Write each dataframe to a different worksheet.
            main_df.to_excel(writer, sheet_name='Sheet1', index=False)
            # Close the Pandas Excel writer and output the Excel file to the buffer
            writer.save()

            download2 = st.download_button(
                    label="Download data as Excel",
                    data=buffer,
                    file_name='rakuten.xlsx',
                    mime='application/vnd.ms-excel'
            )

        df_bar = main_df.groupby(['BRAND', 'GENRE_NAME'])['PRICE'].mean()
        df_bar = df_bar.reset_index()
        df_bar_occ = df_bar[df_bar['BRAND'] == 'LOCCITANE']
        df_bar_shi = df_bar[df_bar['BRAND'] == 'SHISEIDO']

        # st.dataframe(df_bar, height=600)

        # plot plot
        # fig = go.Figure(data=[
                # go.Bar(name='L\OCCITANE', x=df_bar_occ['PRICE'].astype(int), y=df_bar_occ['GENRE_NAME']),
                # go.Bar(name='SHISEIDO', x=df_bar_shi['PRICE'].astype(int), y=df_bar_shi['GENRE_NAME'])], textposition='auto', orientation='h')

        # fig.update_layout(template="plotly_white", height=700)
       # fig.update_layout(title_text="Average Price by Genre",
                          # title_font_family="sans-serif",
                          # title_font_color="dark grey",
                          # barmode='group')

        # st.plotly_chart(fig, theme="streamlit", use_container_width=True, height=700)
