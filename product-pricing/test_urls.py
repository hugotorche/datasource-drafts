# Import: you may need to also import the packages used in function
from get_urls import parse_sitemap

# Run function to test the result
brand = 'loccitane'
country = 'japan'
url = 'https://jp.loccitane.com/sitemap_0.xml'
df = parse_sitemap(brand, country, url,["loc"])

def test_existing_volume():
        assert df.shape[0] > 0, print((f'Total Rows:{df.shape[0]}'))

def test_columns_has_values():
        for column in df.columns: 
                assert len(df[column].unique()) > 0, print(f'{column}:{len(df[column].unique())}')

def test_no_url_duplicates():
        column_to_check = 'loc'
        duplicates = df[df[column_to_check].duplicated()]
        assert len(duplicates) == 0, print(f'Url Duplicates:{len(duplicates)}')

# Run the following command to run the tests: pytest -v -s 
# -v allow function by function display and -s show the previous prints if needed