const axios = require('axios');
const fs = require('fs');
const { v4: uuidv4 } = require('uuid'); // Import uuid and use v4 method as uuidv4

// Function to read the config from a JSON file
function loadConfig() {
  const credentialsFile = process.env.AZURE_TRANSLATOR_CREDENTIALS_FILE;
  if (!credentialsFile || !credentialsFile.trim()) {
    throw new Error("Missing environment variable AZURE_TRANSLATOR_CREDENTIALS_FILE");
  }
  const rawdata = fs.readFileSync(credentialsFile.trim());
  return JSON.parse(rawdata);
}

// Function to translate a string into English using Azure Cognitive Services
async function translateToEnglish(textToTranslate) {
  const { subscription_key, endpoint, location } = loadConfig();
  const path = '/translate';
  const constructed_url = endpoint + path;

  const params = {
    'api-version': '3.0',
    'to': 'en'
  };

  const headers = {
    'Ocp-Apim-Subscription-Key': subscription_key,
    'Ocp-Apim-Subscription-Region': location,
    'Content-type': 'application/json',
    'X-ClientTraceId': uuidv4() // Use uuidv4() to generate a unique client trace id
  };

  // You can pass more than one object in body.
  const body = [{
    'text': textToTranslate
  }];

  try {
    const response = await axios.post(constructed_url, body, {
      params,
      headers
    });
    const responseText = await response.data[0].translations[0].text
    return responseText;
  } catch (error) {
    console.error('Error translating text:', error);
    throw error;
  }
}

// Export the function so you can use it in other files
module.exports = {
  translateToEnglish,
};
