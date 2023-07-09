// Setting modules and variables
const product_urls = require('./urls_filter.js');
const fs = require('fs');
const puppeteer = require('puppeteer');
const loading_date_price = require('./delta.js');
const yaml = require('js-yaml');
const country = process.argv[2];
const brand = process.argv[3];

// Get YAML properties
const configPath = 'config.yml';
const configData = fs.readFileSync(configPath, 'utf8');
const config = yaml.load(configData);
const properties = config[brand];

// Define the properties
const {
  url_pattern_product,
  url_pattern_category,
  product_element,
  price_element,
  category_element,
  category_sub_element
} = properties;

(async () => {
  // Set up Puppeteer
  const browser = await puppeteer.launch({ headless: false });
  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 1400 });

  // Get product urls from DB
  const urls = await product_urls(country, brand);
  const delay = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));

  // Init target Array
  const data = [];

  // Scrape data
  for (let i = 0; i < 10; i++) {
    console.log('Product ',i);
    const url = urls[i].loc;
    console.log(url);
    const decoded_url = brand == 'dior' ? decodeURI(url) : url;

    // Get Product for url
    const product_url = decoded_url.match(eval(url_pattern_product))[1];

    // Get Category for url
    let category_url;
    if (brand == 'dior') {
      const categoryMapping = {
        フレグランス: "フレグランス", パルファン: "フレグランス",
        スプレー: "スプレー",
        キャンドル: "キャンドル",
        パウダ: "パウダ",
        バーム:"スキンケア", 肌:"スキンケア",
        ソープ: "ソープ",
        ボディ:"ボディケア",
        リップスティック: "フェイスケア", エージング: "フェイスケア"
      };
      category_url = Object.keys(categoryMapping).find(key => decoded_url.includes(key)) || "None";  
    } else {
      category_url = decoded_url.match(eval(url_pattern_category))[1];
    }

    await page.goto(url);
    await delay(2000);

    const dataItem = {
      url: url,
      product_url: product_url,
      category_url: category_url,
      product: null,
      pricenum: null,
      category: null,
      loading_date_price: loading_date_price,
      price_eur: null
    };

    try {
      // Product and Price from Class Names
      const productElement = await page.waitForSelector(String(product_element), { visible: true });
      const product = await page.evaluate(element => element.textContent, productElement);
      const priceElement = await page.waitForSelector(String(price_element), { visible: true });
      const price = await page.evaluate(element => element.textContent, priceElement);

      // Get highlighted category
      let category;
      if (brand != 'chanel') {
        const categoryElement = await page.waitForSelector(String(category_element), { visible: true }, {index: 1});
        category = await categoryElement.$eval(String(category_sub_element), (element) => element.getAttribute('aria-label'));
      } else {
        category = await page.evaluate(() => {
          const xpath = '//*[@id="main-navigation"]/ul[1]';
          const result = document.evaluate(xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null);
          const ul = result.singleNodeValue;
  
          if (!ul) {
            return null;
          }
  
          const liItems = Array.from(ul.querySelectorAll('li'));
          for (const li of liItems) {
            const span = li.querySelector('span[style]');
  
            if (span) {
              return span.textContent.trim();
            }
          }
  
          return null;
        });
      }

      // Push data items
      dataItem.product_url = product_url.replaceAll("-"," ");
      dataItem.product = product.toLowerCase();
      dataItem.pricenum = parseFloat(price.replace(/[^0-9.]/g, "")); // Only keeping numerical characters from price variable
      dataItem.category = category.toLowerCase();
      dataItem.loading_date_price = loading_date_price;
      dataItem.price_eur = dataItem.pricenum / urls[i].rate;
      data.push(dataItem);

    } catch (error) {
      console.log(error);
      console.log('Error occurred for URL:', url);
    }
  }

  // Print the result
  console.log(data);

  // Insert data into the "f_website_prices" table
  for (const item of data) {
    const query = `
    INSERT INTO public.f_website_prices (url, product_url, category_url, product, price, category, loading_date_price, price_eur)
    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
    ON CONFLICT (url)
    DO UPDATE SET product = EXCLUDED.product, price = EXCLUDED.price, category = EXCLUDED.category, loading_date_price = EXCLUDED.loading_date_price, price_eur = EXCLUDED.price_eur;
  `;
  const values = [item.url, item.product_url, item.category_url, item.product, item.pricenum, item.category, item.loading_date_price, item.price_eur];

  client.query(query, values, (error, result) => {
    if (error) {
      console.error('Error inserting data:', error);
    } else {
      console.log('Data inserted or updated successfully');
    }
  });
  }

  // Close browser and db connection
  await browser.close();
  client.end();
})();
