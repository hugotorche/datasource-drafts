// Setting modules and variables
const loading_date_price = require('../delta.js');
const puppeteer = require('puppeteer');
const fs = require('fs');
const { Client } = require('pg');
const passwordFilePath = '/Users/hugotorche/KeyVault/db_pass.txt';
const password = fs.readFileSync(passwordFilePath, 'utf8');
const country = process.argv[2];

(async () => {
  // Set up Puppeteer
  const browser = await puppeteer.launch({ headless: false, args: ['--start-fullscreen']});
  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 1400});

  // Zoom out to get everything
  await page.evaluate(() => {
    document.body.style.zoom = "75%"; // Adjust the zoom level as needed
  });

  // Connect to DB
  const client = new Client({
    user: 'hugotorche',
    password: password,
    host: 'localhost',
    port: 5432,
    database: 'DWH'
  });
  await client.connect();

  // Send DB query
  const sql = `
    SELECT *
    FROM public.f_website_urls
    WHERE brand = 'dior beauty'
    AND country = 'france'
    ORDER BY RANDOM();
  `;
  const dbResult = await client.query(sql);
  const urls = dbResult.rows.filter(row => row.loc.includes('/products/'));

  // Delay function to be reused when needed
  const delay = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));

  // Init target Array
  const data = [];

  // Scrape data
  for (let i = 0; i < 10; i++) {
    console.log('Product ',i);
    const url = urls[i].loc;
    const decoded_url = decodeURI(url);
    
    // Get Product for url
    const p_pattern = /([^\/]+)-([^-]+)/;
    const product_url = decoded_url.match(p_pattern)[1];

    // Get Category for url: only beauty here
    const categoryMapping = {
      beauty: "beauty"
    };
    const category_url = Object.keys(categoryMapping).find(key => decoded_url.includes(key)) || "None";

    // Load page
    await page.goto(url);
    await delay(2000);
    
    // Skip cookies and country page
    if (i == 0) {
      try {
        const cookies = await page.waitForXPath('/html/body/div[12]/div[2]/div/div/div[2]/div/div/button[2]', { visible: true });
        await cookies.click();
      } catch (error) {
        console.log('Cookies button not found');
      }
      await delay(2000);
      try {
        const countries = await page.waitForXPath('/html/body/div[8]/div/div/div[1]/button', { visible: true });
        await countries.click();
      } catch (error) {
        console.log('Countries button not found');
      }
    }

    // Define Data
    const dataItem = {
      url: url,
      product_url: product_url,
      category_url: category_url,
      product: null,
      pricenum: null,
      category: null
    };

    try {
      // Product and Price from Class Names
      const productElement = await page.waitForSelector('.product-detail__name', { visible: true });
      const product = await page.evaluate(element => element.textContent, productElement);

      // For Price, match the € sign
      const priceElement = await page.waitForSelector('.prices-add-to-cart-actions', { visible: true });
      const priceText = await page.evaluate(element => element.textContent, priceElement);
      const pattern = /\s(.*)\s€/;
      const price = priceText.match(pattern)[1];

      // Get highlighted category
      const categoryElement = await page.waitForXPath('/html/body/div[2]/header/div[3]/div[1]/div/div[1]/div/ul', { visible: true });
      const categoryText = await page.evaluate(element => {
        const li = element.querySelector('li.active > a');
        if (li) {
          return li.textContent.trim();
        } else {
          return "Null";
        }
      }, categoryElement);
     
      // Push data items
      dataItem.product_url = product_url.replaceAll("-"," ");
      dataItem.product = product.toLowerCase().replaceAll("\n","");
      dataItem.pricenum = parseFloat(price.replaceAll(/[^0-9.,]/g, "")); // Only keeping numerical characters from price variable
      dataItem.category = categoryText.toLowerCase();
      data.push(dataItem);

    } catch (error) {
      console.log('Error occurred for URL:', url);
    }
  }

  // Print the result
  console.log(data);

  // Insert data into the "f_website_prices" table
  for (const item of data) {
  const query = `
    INSERT INTO public.f_website_prices (url, product_url, category_url, product, price, category)
    VALUES ($1, $2, $3, $4, $5, $6)
    ON CONFLICT (url)
    DO UPDATE SET product = EXCLUDED.product, price = EXCLUDED.price, category = EXCLUDED.category;
  `;
  const values = [item.url, item.product_url, item.category_url, item.product, item.pricenum, item.category];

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
