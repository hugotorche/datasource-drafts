import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import pandas as pd
import datetime

def get_articles(query, num_articles=10, start_date=None, end_date=None, source="google", language="en"):
    if source == "google":
        # Make a GET request to the Google News RSS feed
        url = f"https://news.google.com/rss/search?q={query}&hl={language}&gl=US"
    elif source == "bing":
        # Make a GET request to the Bing News RSS feed
        url = f"https://www.bing.com/news/search?q={query}&format=rss&mkt={language}-US"
    if start_date:
        url += f"&start={start_date}"
    if end_date:
        url += f"&end={end_date}"
    response = requests.get(url)

    # Parse the response as XML
    root = ET.fromstring(response.content)

    # Create an empty list to store the articles
    articles = []

    # Iterate over all the "item" elements in the XML
    for item in root.findall("./channel/item")[:num_articles]:
        # Get the title, description, and date of the article
        title = item.find("title").text
        title = title.rsplit("...", 1)[0]

        if source == "bing": 
            description = item.find("description").text
        elif source == "google": 
            description = item.find("{http://purl.org/rss/1.0/modules/content/}encoded")
            if description is None:
                # Fall back to the description element if the content:encoded element is not present
                description = item.find("description").text
            else:
                description = description.text
        description = description.rsplit("...", 1)[0]

        date = item.find("pubDate").text

        # Parse the HTML in the description element and extract the text content
        soup = BeautifulSoup(description, "html.parser")
        description = soup.get_text()

        # Add the article to the list
        articles.append({"query": query, "source": source, "title": title, "description": description, "date": date})

    # Create a DataFrame from the list of articles
    df = pd.DataFrame(articles)

    return df

# Get the current date and time
now = datetime.datetime.now()
# Get all the articles from the past week
start_date = (now - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
end_date = now.strftime("%Y-%m-%d")
query = "Guerlain"

df = get_articles(query, source="google", language="en", num_articles=50, start_date=start_date, end_date=end_date)
df.to_csv('rssnews-scraping/result.csv')