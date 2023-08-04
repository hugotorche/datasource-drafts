const fs = require('fs');
const axios = require('axios');

// Function to read the config from a JSON file
function loadConfig() {
  const configPath = '/Users/hugotorche/KeyVault/microsoft_translate_credentials.json';
  const rawdata = fs.readFileSync(configPath);
  return JSON.parse(rawdata);
}

// Function to translate a string into English using Azure Cognitive Services
async function translateToEnglish(textToTranslate) {
  const { subscription_key, endpoint, location } = loadConfig();

  const params = {
    'api-version': '3.0',
    to: 'en', // English
  };

  try {
    const response = await axios.post(endpoint, 
      [{
        text: textToTranslate,
      }],
      {
        params,
        headers: {
          'Ocp-Apim-Subscription-Key': subscription_key,
          'Ocp-Apim-Subscription-Region': location,
          'Content-Type': 'application/json',
        },
      }
    );

    console.log(response.data);
    const translation = response.data[0].translations[0].text;
    
    return translation;
  } catch (error) {
    console.error('Error translating text:', error);
    throw error;
  }
}

// Usage example:
const textToTranslate = 'アンブル ニュイ フレグランス'; // JP text to translate

translateToEnglish(textToTranslate)
  .then((translation) => {
    console.log('Translation:', translation);
  })
  .catch((error) => {
    console.error('Error:', error);
  });

// Export the function so you can use it in other files
module.exports = {
  translateToEnglish,
};
