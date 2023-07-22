// Setting modules and variables
const { product_urls, send_prices, close_db } = require('./db.js');
const { get_segment_JP, get_segment_EN, segment_EN_to_JP, segment_JP_to_EN} = require('./segment.js');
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
  url_pattern_segment,
  product_element,
  price_element,
  segment_element,
  pattern_segment
} = properties;

(async () => {
  // Set up Puppeteer
  const browser = await puppeteer.launch({ headless: false, args: ['--start-fullscreen'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 1400 });

  // Get product urls from DB
  const urls = await product_urls(country, brand);
  const delay = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));

  // Init target Array
  const data = [];

  // Scrape data
  for (let i = 0; i < 1; i++) {
    console.log('Product ',i);
    const url = urls[i].loc;
    const decoded_url = brand == 'dior' ? decodeURI(url) : url;
    console.log(decoded_url);

    // Get Product from url
    const product_url = decoded_url.match(eval(url_pattern_product))[1].replaceAll("-"," ");

    // Get Segment from url
    let segment_url;
    if (brand == 'dior') {
      const segmentFunc = await get_segment_JP(decoded_url);
      segment_url = segmentFunc;  
    } else if (brand == 'chanel') {
      const segment_en = decoded_url.match(eval(url_pattern_segment))[1];
      const segment_jp = await segment_EN_to_JP(segment_en);
    }

    await page.goto(url);
    await delay(2000);

    const dataItem = {
      url: url,
      product_jp: null,
      product_en: null,
      segment_jp: null,
      segment_en: null,
      pricenum: null,
      price_eur: null,
      loading_date_price: loading_date_price,
    };

    try {
      // Product and Price from Class Names
      const productElement = await page.waitForSelector(String(product_element), { visible: true });
      const product = await page.evaluate(element => element.textContent, productElement);
      const priceElement = await page.waitForSelector(String(price_element), { visible: true });
      const price = await page.evaluate(element => element.textContent, priceElement);

      // Get highlighted segment
      let segment;
      if (brand != 'chanel') {
        try {
        // segment = await segmentElement.$eval(String(segment_sub_element), (element) => element.getAttribute('aria-label'));
        const segmentElement = await page.waitForSelector(String(segment_element), { visible: true });
        const textElement = await page.evaluate((element) => element.textContent, segmentElement);
        const matchElement = await get_segment_EN(textElement.match(eval(pattern_segment))[1]);
        segment = matchElement;
      }
        catch (error) {segment = "None";}
      } else {
        const segmentElement = await get_segment_JP(product);
        segment = segmentElement;
        console.log(product);
        console.log(segment);
      }

      // Push data items
      dataItem.product_jp = product_url;
      dataItem.product_en = product.toLowerCase();
      dataItem.segment_jp = segment_jp;
      dataItem.segment_en = segment_jp_en;
      dataItem.pricenum = parseFloat(price.replace(/[^0-9.]/g, "")); // Only keeping numerical characters from price variable
      dataItem.price_eur = dataItem.pricenum / urls[i].rate;
      dataItem.loading_date_price = loading_date_price;
      
      data.push(dataItem);

    } catch (error) {
      console.log(error);
      console.log('Error occurred for URL:', decoded_url);
    }
  }
  
  // Print the result and send data to db
  console.log(data);
  //await send_prices(data);

  // Close db connection and browser
  await browser.close();
  await close_db();
})();
