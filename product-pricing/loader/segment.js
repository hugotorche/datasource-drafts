// Import modules
// ...


async function get_segment_JP(url) {
    
    const segmentMappingJP = {
        // SKIN CARE : TO BE COMPLETED BY CATEGORY
        バーム:"スキンケア", 肌:"スキンケア", スキンケア: "スキンケア",
        
        // FACE CARE 
        エイジング: "フェイスケア", マスク: "フェイスケア", 
        クレンザ: "フェイスケア", セラム: "フェイスケア",
        血清: "フェイスケア", エージング: "フェイスケア",
    
        // BODY CARE
        ハンド: "ボディケア", ボディ:"ボディケア", ネイル: "ボディケア", 
        手: "ボディケア", 足: "ボディケア", レッグ: "ボディケア", フィート: "ボディケア", 
        フット: "ボディケア", サンケア: "ボディケア",
    
        // FRAGRANCES
        フレグランス: "フレグランス", パルファン: "フレグランス", 
        香水: "フレグランス", パフューム: "フレグランス",
    
        // MAKE UP
        リップスティック: "メイクアップ", メイクアップ: "メイクアップ", 
        メーキャップ: "メイクアップ", 化粧: "メイクアップ", リップ: "メイクアップ",
    
        // HAIR CARE
        ヘア: "ヘアケア", コンディトナ: "ヘアケア", シャンプ: "ヘアケア",
    
        // HOME
        キャンドル: "ホーム", ホーム: "ホーム", 家: "ホーム",
    
        // TOILETRIES
        バス: "トイレ", ソープ: "トイレ", 歯: "トイレ", トゥース: "トイレ"
      };

    const matchingKey = Object.keys(segmentMappingJP).find(key => url.includes(key));
    return matchingKey ? segmentMappingJP[matchingKey] : "None";

};

async function get_segment_EN(url) {

    const segmentMappingEN = {
      // スキンケア : TO BE COMPLETED BY CATEGORY 
      バーム:"skincare", 肌:"skincare", スキンケア: "skincare",
      
      // フェイスケア
      エイジング: "facecare", マスク: "facecare", 
      クレンザ: "facecare", セラム: "facecare",
      血清: "facecare", エージング: "facecare",
  
      // ボディケア
      ハンド: "bodycare", ボディ:"bodycare", ネイル: "bodycare", 
      手: "bodycare", 足: "bodycare", レッグ: "bodycare", フィート: "bodycare", 
      フット: "bodycare", サンケア: "bodycare",
  
      // フレグランス
      フレグランス: "fragrance", パルファン: "fragrance", 
      香水: "fragrance", パフューム: "fragrance",
  
      // メイクアップ
      リップスティック: "makeup", メイクアップ: "makeup", 
      メーキャップ: "makeup", 化粧: "makeup", リップ: "makeup",
  
      // ヘアケア
      ヘア: "haircare", コンディトナ: "haircare", シャンプ: "haircare",
  
      // ホーム
      キャンドル: "home", ホーム: "home", 家: "home",
  
      // トイレ
      バス: "toiletries", ソープ: "toiletries", 歯: "toiletries", トゥース: "toiletries"
    };

    const matchingKey = Object.keys(segmentMappingEN).find(key => url.includes(key));
    return matchingKey ? segmentMappingEN[matchingKey] : "None";

};

async function segment_EN_to_JP(text) {
  const segment_JP = ['スキンケア', 'フェイスケア', 'ボディケア', 'フレグランス', 'メイクアップ', 'ヘアケア', 'ホーム', 'トイレ'];
  const segment_EN = ["skincare", "facecare", "bodycare", "fragrance", "makeup", "haircare", "home", "toiletries"];

  const result = segment_JP[segment_EN.indexOf(text)] || 'None';

  return result; 
}

module.exports = {get_segment_JP, get_segment_EN, segment_EN_to_JP};