"""Multilingual translation and localized explanation helpers for AGROSMART.

Supports English ('en'), Kannada ('kn'), and Hindi ('hi') across all 40 crops and 9 cities.
"""

from __future__ import annotations

LANGUAGES: dict[str, str] = {
    "en": "English",
    "kn": "ಕನ್ನಡ (Kannada)",
    "hi": "हिन्दी (Hindi)",
}

CROP_NAMES: dict[str, dict[str, str]] = {
    "rice": {"en": "Rice", "kn": "ಭತ್ತ (ಅಕ್ಕಿ)", "hi": "चावल (धान)"},
    "maize": {"en": "Maize", "kn": "ಮೆಕ್ಕೆಜೋಳ", "hi": "मक्का"},
    "ragi": {"en": "Ragi (Finger Millet)", "kn": "ರಾಗಿ", "hi": "रागी (मडुआ)"},
    "jowar": {"en": "Jowar (Sorghum)", "kn": "ಜೋಳ", "hi": "ज्वार"},
    "bajra": {"en": "Bajra (Pearl Millet)", "kn": "ಸಜ್ಜೆ", "hi": "बाजरा"},
    "wheat": {"en": "Wheat", "kn": "ಗೋಧಿ", "hi": "गेहूँ"},
    "chickpea": {"en": "Chickpea", "kn": "ಕಡಲೆ", "hi": "चना"},
    "kidneybeans": {"en": "Kidney Beans", "kn": "ರಾಜ್ಮಾ", "hi": "राजमा"},
    "pigeonpeas": {"en": "Pigeon Peas (Tur)", "kn": "ತೊಗರಿ", "hi": "अरहर (तूर)"},
    "mothbeans": {"en": "Moth Beans", "kn": "ಮಟಕಿ", "hi": "मोठ"},
    "mungbean": {"en": "Mung Bean", "kn": "ಹೆಸರು ಕಾಳು", "hi": "मूंग"},
    "blackgram": {"en": "Black Gram", "kn": "ಉದ್ದು", "hi": "उड़द"},
    "lentil": {"en": "Lentil", "kn": "ಮಸೂರ್ ದಾಲ್", "hi": "मसूर"},
    "groundnut": {"en": "Groundnut (Peanut)", "kn": "ಶೇಂಗಾ (ಕಡಲೆಕಾಯಿ)", "hi": "मूंगफली"},
    "soybean": {"en": "Soybean", "kn": "ಸೋಯಾಬೀನ್", "hi": "सोयाबीन"},
    "sunflower": {"en": "Sunflower", "kn": "ಸೂರ್ಯಕಾಂತಿ", "hi": "सूरजमुखी"},
    "sesame": {"en": "Sesame (Til)", "kn": "ಎಳ್ಳು", "hi": "तिल"},
    "mustard": {"en": "Mustard", "kn": "ಸಾಸಿವೆ", "hi": "सरसों"},
    "sugarcane": {"en": "Sugarcane", "kn": "ಕಬ್ಬು", "hi": "गन्ना"},
    "cotton": {"en": "Cotton", "kn": "ಹತ್ತಿ", "hi": "कपास"},
    "jute": {"en": "Jute", "kn": "ಸೆಣಬು", "hi": "जूट"},
    "coffee": {"en": "Coffee", "kn": "ಕಾಫಿ", "hi": "कॉफी"},
    "arecanut": {"en": "Arecanut", "kn": "ಅಡಿಕೆ", "hi": "सुपारी"},
    "coconut": {"en": "Coconut", "kn": "ತೆಂಗು", "hi": "नारियल"},
    "pepper": {"en": "Black Pepper", "kn": "ಕಾಳುಮೆಣಸು", "hi": "काली मिर्च"},
    "cardamom": {"en": "Cardamom", "kn": "ಏಲಕ್ಕಿ", "hi": "इलायची"},
    "turmeric": {"en": "Turmeric", "kn": "ಅರಿಶಿನ", "hi": "हल्दी"},
    "chilli": {"en": "Chilli", "kn": "ಮೆಣಸಿನಕಾಯಿ", "hi": "मिर्च"},
    "tomato": {"en": "Tomato", "kn": "ಟೊಮೆಟೊ", "hi": "टमाटर"},
    "onion": {"en": "Onion", "kn": "ಈರುಳ್ಳಿ", "hi": "प्याज"},
    "potato": {"en": "Potato", "kn": "ಆಲೂಗಡ್ಡೆ", "hi": "आलू"},
    "pomegranate": {"en": "Pomegranate", "kn": "ದಾಳಿಂಬೆ", "hi": "अनार"},
    "banana": {"en": "Banana", "kn": "ಬಾಳೆಹಣ್ಣು", "hi": "केला"},
    "mango": {"en": "Mango", "kn": "ಮಾವು", "hi": "आम"},
    "grapes": {"en": "Grapes", "kn": "ದ್ರಾಕ್ಷಿ", "hi": "अंगूर"},
    "watermelon": {"en": "Watermelon", "kn": "ಕಲ್ಲಂಗಡಿ", "hi": "तरबूज"},
    "muskmelon": {"en": "Muskmelon", "kn": "ಕರಬೂಜ", "hi": "खरबूजा"},
    "apple": {"en": "Apple", "kn": "ಸೇಬು", "hi": "सेब"},
    "orange": {"en": "Orange", "kn": "ಕಿತ್ತಳೆ", "hi": "संतरा"},
    "papaya": {"en": "Papaya", "kn": "ಪಪ್ಪಾಯಿ", "hi": "पपीता"},
}

MARKET_NAMES: dict[str, dict[str, str]] = {
    "Davangere": {"en": "Davangere", "kn": "ದಾವಣಗೆರೆ", "hi": "दावणगेरे"},
    "Bengaluru": {"en": "Bengaluru", "kn": "ಬೆಂಗಳೂರು", "hi": "बेंगलुरु"},
    "Hubballi": {"en": "Hubballi", "kn": "ಹುಬ್ಬಳ್ಳಿ", "hi": "हुबली"},
    "Mysuru": {"en": "Mysuru", "kn": "ಮೈಸೂರು", "hi": "मैसूर"},
    "Belagavi": {"en": "Belagavi", "kn": "ಬೆಳಗಾವಿ", "hi": "बेलगावी"},
    "Shivamogga": {"en": "Shivamogga", "kn": "ಶಿವಮೊಗ್ಗ", "hi": "शिवमोग्गा"},
    "Mangaluru": {"en": "Mangaluru", "kn": "ಮಂಗಳೂರು", "hi": "मंगलुरु"},
    "Kalaburagi": {"en": "Kalaburagi", "kn": "ಕಲಬುರಗಿ", "hi": "कलबुर्गी"},
    "Mandya": {"en": "Mandya", "kn": "ಮಂಡ್ಯ", "hi": "मांड्या"},
}

FEATURE_LABELS: dict[str, dict[str, str]] = {
    "N": {"en": "Nitrogen (N)", "kn": "ಸಾರಜನಕ (N)", "hi": "नाइट्रोजन (N)"},
    "P": {"en": "Phosphorus (P)", "kn": "ರಂಜಕ (P)", "hi": "फॉस्फोरस (P)"},
    "K": {"en": "Potassium (K)", "kn": "ಪೊಟ್ಯಾಸಿಯಮ್ (K)", "hi": "पोटाशियम (K)"},
    "temperature": {"en": "Temperature (°C)", "kn": "ತಾಪಮಾನ (°C)", "hi": "तापमान (°C)"},
    "humidity": {"en": "Humidity (%)", "kn": "ತೇವಾಂಶ (%)", "hi": "आर्द्रता (%)"},
    "ph": {"en": "Soil pH", "kn": "ಮಣ್ಣಿನ pH", "hi": "मिट्टी का pH"},
    "rainfall": {"en": "Rainfall (mm)", "kn": "ಮಳೆ (mm)", "hi": "वर्षा (mm)"},
    "N_P_ratio": {"en": "N/P Nutrient Ratio", "kn": "N/P ಪೋಷಕಾಂಶ ಅನುಪಾತ", "hi": "N/P पोषक अनुपात"},
    "N_K_ratio": {"en": "N/K Nutrient Ratio", "kn": "N/K ಪೋಷಕಾಂಶ ಅನುಪಾತ", "hi": "N/K पोषक अनुपात"},
    "P_K_ratio": {"en": "P/K Nutrient Ratio", "kn": "P/K ಪೋಷಕಾಂಶ ಅನುಪಾತ", "hi": "P/K पोषक अनुपात"},
    "NPK_sum": {"en": "Total NPK Level", "kn": "ಒಟ್ಟು NPK ಮಟ್ಟ", "hi": "कुल NPK स्तर"},
}

FARMING_TIPS: dict[str, dict[str, str]] = {
    "rice": {
        "en": "Maintain 2–5 cm standing water during vegetative growth and apply nitrogen in split doses.",
        "kn": "ಸಸ್ಯ ಬೆಳವಣಿಗೆಯ ಹಂತದಲ್ಲಿ 2–5 ಸೆಂ.ಮೀ ನೀರನ್ನು ನಿಲ್ಲಿಸಿ ಮತ್ತು ಸಾರಜನಕವನ್ನು ಹಂತ ಹಂತವಾಗಿ ನೀಡಿ.",
        "hi": "वानस्पतिक वृद्धि के दौरान खेत में 2–5 सेमी पानी बनाए रखें और नाइट्रोजन को विभाजित खुराकों में दें।",
    },
    "maize": {
        "en": "Ensure good drainage to avoid waterlogging; side-dress nitrogen at knee-high stage.",
        "kn": "ನೀರು ನಿಲ್ಲದಂತೆ ಉತ್ತಮ ಬಸಿದುಹೋಗುವ ವ್ಯವಸ್ಥೆ ಮಾಡಿ; ಮೊಣಕಾಲು ಎತ್ತರದ ಹಂತದಲ್ಲಿ ಸಾರಜನಕ ನೀಡಿ.",
        "hi": "जलभराव से बचने के लिए अच्छी जल निकासी रखें; घुटने तक की ऊंचाई पर नाइट्रोजन की टॉप-ड्रेसिंग करें।",
    },
    "ragi": {
        "en": "Sow in well-drained red sandy loam soil; intercrop with pigeonpea or field bean for better returns.",
        "kn": "ನೀರು ಬಸಿದುಹೋಗುವ ಕೆಂಪು ಮರಳು ಮಿಶ್ರಿತ ಮಣ್ಣಿನಲ್ಲಿ ಬಿತ್ತನೆ ಮಾಡಿ; ತೊಗರಿ ಅಥವಾ ಅವರೆಯೊಂದಿಗೆ ಅಂತರ ಬೆಳೆ ಬೆಳೆಯಿರಿ.",
        "hi": "अच्छी जल निकासी वाली लाल दोमट मिट्टी में बुवाई करें; बेहतर लाभ के लिए अरहर के साथ अंतर-फसल उगाएं।",
    },
    "jowar": {
        "en": "Conserve soil moisture with ridge-and-furrow sowing and control shoot fly early.",
        "kn": "ಸಾಲು ಮತ್ತು ಬದು ಪದ್ಧತಿಯಲ್ಲಿ ಬಿತ್ತನೆ ಮಾಡಿ ತೇವಾಂಶ ಉಳಿಸಿ ಮತ್ತು ಕಾಂಡ ನೊಣವನ್ನು ಆರಂಭದಲ್ಲೇ ನಿಯಂತ್ರಿಸಿ.",
        "hi": "मेड़ और नाली विधि से नमी बचाएं और शुरुआत में ही शूट फ्लाई कीट का नियंत्रण करें।",
    },
    "sugarcane": {
        "en": "Adopt paired-row planting with drip fertigation and trash mulching to save 30% water.",
        "kn": "ಹನಿ ನೀರಾವರಿ ಮತ್ತು ರವದಿ ಮಲ್ಚಿಂಗ್‌ನೊಂದಿಗೆ ಜೋಡಿ ಸಾಲು ನಾಟಿ ಮಾಡಿ 30% ನೀರು ಉಳಿಸಿ.",
        "hi": "ड्रिप फर्टिगेशन और पत्तियों की मल्चिंग के साथ दोहरी कतार रोपण अपनाएं।",
    },
    "groundnut": {
        "en": "Apply gypsum (500 kg/ha) at pegging stage for well-filled pods and higher oil content.",
        "kn": "ಕಾಯಿ ತುಂಬಲು ಮತ್ತು ಎಣ್ಣೆ ಅಂಶ ಹೆಚ್ಚಿಸಲು ಹೂ ಬಿಡುವ ಹಂತದಲ್ಲಿ ಜಿಪ್ಸಮ್ (500 ಕೆಜಿ/ಹೆ) ಬಳಸಿ.",
        "hi": "अच्छी फली भराव और तेल की मात्रा बढ़ाने के लिए पैगिंग अवस्था में जिप्सम डालें।",
    },
    "arecanut": {
        "en": "Provide proper drainage during heavy monsoon and apply Bordeaux mixture against fruit rot.",
        "kn": "ಭಾರೀ ಮಳೆಗಾಲದಲ್ಲಿ ಉತ್ತಮ ಬಸಿದುಹೋಗುವ ವ್ಯವಸ್ಥೆ ಮಾಡಿ ಮತ್ತು ಕೊಳೆ ರೋಗ ತಡೆಯಲು ಬೋರ್ಡೋ ದ್ರಾವಣ ಸಿಂಪಡಿಸಿ.",
        "hi": "भारी मानसून में अच्छी जल निकासी रखें और फल सड़न से बचाव के लिए बोर्डो मिश्रण का छिड़काव करें।",
    },
    "chilli": {
        "en": "Use raised beds with mulching, and monitor thrips and mites with timely neem/sticky traps.",
        "kn": "ಏರು ಮಡಿಗಳಲ್ಲಿ ಮಲ್ಚಿಂಗ್ ಬಳಸಿ ಮತ್ತು ನುಸಿ ಹಾಗೂ ಥ್ರಿಪ್ಸ್ ನಿಯಂತ್ರಣಕ್ಕೆ ಅಂಟು ಬಲೆ ಬಳಸಿ.",
        "hi": "मल्चिंग के साथ उठी हुई क्यारियों का उपयोग करें और थ्रिप्स व माइट्स की निगरानी करें।",
    },
    "tomato": {
        "en": "Stake plants early, use drip irrigation, and avoid overhead watering to prevent blight.",
        "kn": "ಸಸಿಗಳಿಗೆ ಆಧಾರ ಕೋಲು ನೀಡಿ, ಹನಿ ನೀರಾವರಿ ಬಳಸಿ ಮತ್ತು ಅಂಗಮಾರಿ ತಡೆಯಲು ಮೇಲಿನಿಂದ ನೀರು ಹಾಕಬೇಡಿ.",
        "hi": "पौधों को सहारा दें, ड्रिप सिंचाई अपनाएं और झुलसा रोग से बचने के लिए ऊपर से पानी न डालें।",
    },
    "onion": {
        "en": "Stop irrigation 10–15 days before harvest and cure bulbs in shade for longer storage life.",
        "kn": "ಕೊಯ್ಲಿಗೆ 10–15 ದಿನಗಳ ಮುನ್ನ ನೀರಾವರಿ ನಿಲ್ಲಿಸಿ ಮತ್ತು ನೆರಳಿನಲ್ಲಿ ಒಣಗಿಸಿ ದೀರ್ಘಕಾಲ ಸಂಗ್ರಹಿಸಿ.",
        "hi": "कटाई से 10–15 दिन पहले सिंचाई बंद करें और लंबे भंडारण के लिए प्याज को छाया में सुखाएं।",
    },
    "chickpea": {
        "en": "Avoid excess irrigation after flowering; well-drained loamy soil prevents wilt.",
        "kn": "ಹೂ ಬಿಟ್ಟ ನಂತರ ಅತಿಯಾದ ನೀರಾವರಿ ತಪ್ಪಿಸಿ; ನೀರು ಬಸಿದುಹೋಗುವ ಮಣ್ಣು ಸೊರಗು ರೋಗ ತಡೆಯುತ್ತದೆ.",
        "hi": "फूल आने के बाद अधिक सिंचाई से बचें; अच्छी जल निकासी वाली दोमट मिट्टी उकठा रोग रोकती है।",
    },
    "pigeonpeas": {
        "en": "Sow with the onset of monsoon on well-drained ridges; intercrop with short-duration pulses.",
        "kn": "ಮುಂಗಾರು ಆರಂಭದಲ್ಲಿ ಏರು ಮಡಿಗಳಲ್ಲಿ ಬಿತ್ತನೆ ಮಾಡಿ; ಅಲ್ಪಾವಧಿ ದ್ವಿದಳ ಧಾನ್ಯಗಳೊಂದಿಗೆ ಅಂತರ ಬೆಳೆ ಬೆಳೆಯಿರಿ.",
        "hi": "मानसून की शुरुआत में मेड़ों पर बुवाई करें; कम अवधि वाली दालों के साथ अंतर-फसल उगाएं।",
    },
    "cotton": {
        "en": "Monitor bollworm incidence regularly and maintain balanced potassium for fiber quality.",
        "kn": "ಕಾಯಿಕೊರಕ ಹುಳುವನ್ನು ನಿಯಮಿತವಾಗಿ ಗಮನಿಸಿ ಮತ್ತು ಉತ್ತಮ ನಾರಿನ ಗುಣಮಟ್ಟಕ್ಕೆ ಪೊಟ್ಯಾಸಿಯಮ್ ಸಮತೋಲನ ಕಾಪಾಡಿ.",
        "hi": "बॉलवर्म कीट की नियमित निगरानी करें और रेशे की गुणवत्ता के लिए संतुलित पोटाशियम बनाए रखें।",
    },
    "banana": {
        "en": "Provide regular drip irrigation, mulching, and high potassium during bunch emergence.",
        "kn": "ನಿಯಮಿತ ಹನಿ ನೀರಾವರಿ, ಮಲ್ಚಿಂಗ್ ಮತ್ತು ಗೊನೆ ಬಿಡುವ ಸಮಯದಲ್ಲಿ ಹೆಚ್ಚಿನ ಪೊಟ್ಯಾಸಿಯಮ್ ಒದಗಿಸಿ.",
        "hi": "नियमित ड्रिप सिंचाई, मल्चिंग और गुच्छे निकलते समय पर्याप्त पोटाशियम प्रदान करें।",
    },
    "coconut": {
        "en": "Apply organic compost in basin rings before monsoon and conserve soil moisture with husk mulching.",
        "kn": "ಮುಂಗಾರಿಗೆ ಮುನ್ನ ಬುಡದ ಸುತ್ತ ಸಾವಯವ ಗೊಬ್ಬರ ಹಾಕಿ ಮತ್ತು ತೆಂಗಿನ ಸಿಪ್ಪೆ ಮಲ್ಚಿಂಗ್‌ನಿಂದ ತೇವಾಂಶ ಉಳಿಸಿ.",
        "hi": "मानसून से पहले थालों में जैविक खाद डालें और नारियल की भूसी से मल्चिंग कर नमी बचाएं।",
    },
    "coffee": {
        "en": "Maintain partial shade canopy (30–40%) and organic mulch to protect soil pH and moisture.",
        "kn": "ಮಣ್ಣಿನ pH ಮತ್ತು ತೇವಾಂಶ ಕಾಪಾಡಲು 30–40% ನೆರಳು ಹಾಗೂ ಸಾವಯವ ಹೊದಿಕೆ ನಿರ್ವಹಿಸಿ.",
        "hi": "मिट्टी के pH और नमी की रक्षा के लिए 30–40% आंशिक छाया और जैविक मल्च बनाए रखें।",
    },
}

DEFAULT_TIP: dict[str, str] = {
    "en": "Follow local soil health card dosages, use certified seeds, and verify live mandi rates prior to sowing.",
    "kn": "ಸ್ಥಳೀಯ ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಶಿಫಾರಸುಗಳನ್ನು ಅನುಸರಿಸಿ, ಪ್ರಮಾಣೀಕೃತ ಬೀಜ ಬಳಸಿ ಮತ್ತು ಬಿತ್ತನೆಗೆ ಮುನ್ನ ಮಂಡಿ ದರ ಪರಿಶೀಲಿಸಿ.",
    "hi": "स्थानीय मृदा स्वास्थ्य कार्ड की खुराक का पालन करें, प्रमाणित बीज उपयोग करें और बुवाई से पहले मंडी भाव जांचें।",
}

UI_STRINGS: dict[str, dict[str, str]] = {
    "app_title": {
        "en": "AGROSMART: AI Crop Recommendation System",
        "kn": "ಆಗ್ರೋಸ್ಮಾರ್ಟ್: AI ಬೆಳೆ ಶಿಫಾರಸು ವ್ಯವಸ್ಥೆ",
        "hi": "एग्रोस्मार्ट: AI फसल अनुशंसा प्रणाली",
    },
    "app_subtitle": {
        "en": "Dual-Pipeline Decision Support combining Soil & Weather Suitability, City-Specific Market Demand, AI Voice, and SHAP Explainability [SDG 2: Zero Hunger]",
        "kn": "ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನ ಸೂಕ್ತತೆ, ನಗರ-ನಿರ್ದಿಷ್ಟ ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ, AI ಧ್ವನಿ ಮತ್ತು SHAP ವಿವರಣೆಗಳನ್ನು ಸಂಯೋಜಿಸುವ ವ್ಯವಸ್ಥೆ [SDG 2: ಶೂನ್ಯ ಹಸಿವು]",
        "hi": "मिट्टी व मौसम उपयुक्तता, शहर-आधारित बाजार मांग, AI वॉइस और SHAP व्याख्या प्रणाली [SDG 2: शून्य भूख]",
    },
    "language_label": {"en": "Language / ಭಾಷೆ / भाषा", "kn": "ಭಾಷೆ (Language)", "hi": "भाषा (Language)"},
    "sidebar_soil": {"en": "Soil Parameters", "kn": "ಮಣ್ಣಿನ ಗುಣಲಕ್ಷಣಗಳು", "hi": "मिट्टी के पैरामीटर"},
    "sidebar_weather": {"en": "Weather Parameters", "kn": "ಹವಾಮಾನ ಗುಣಲಕ್ಷಣಗಳು", "hi": "मौसम के पैरामीटर"},
    "sidebar_market_model": {"en": "City, Market & Ranking Settings", "kn": "ನಗರ, ಮಾರುಕಟ್ಟೆ ಮತ್ತು ಶ್ರೇಣೀಕರಣ", "hi": "शहर, बाजार और रैंकिंग"},
    "market_label": {"en": "Select City / Regional Mandi", "kn": "ನಗರ / ಪ್ರಾದೇಶಿಕ ಮಂಡಿ ಆಯ್ಕೆಮಾಡಿ", "hi": "शहर / क्षेत्रीय मंडी चुनें"},
    "auto_city_climate": {
        "en": "Auto-adapt soil & weather when changing city",
        "kn": "ನಗರ ಬದಲಿಸಿದಾಗ ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನ ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಹೊಂದಿಸಿ",
        "hi": "शहर बदलने पर मिट्टी और मौसम स्वतः अपडेट करें",
    },
    "model_label": {"en": "Agronomic Classifier", "kn": "ಬೆಳೆ ವರ್ಗೀಕರಣ ಮಾದರಿ", "hi": "फसल वर्गीकरण मॉडल"},
    "top_n_label": {"en": "Top-N Recommendations", "kn": "ಟಾಪ್-N ಶಿಫಾರಸುಗಳು", "hi": "शीर्ष-N अनुशंसाएँ"},
    "agro_weight_label": {
        "en": "Agronomic Weight (vs City Market Weight)",
        "kn": "ಕೃಷಿ ಸೂಕ್ತತೆ ತೂಕ (ನಗರ ಮಾರುಕಟ್ಟೆ ತೂಕದ ವಿರುದ್ಧ)",
        "hi": "कृषि उपयुक्तता भार (बनाम शहर बाजार भार)",
    },
    "recommend_btn": {"en": "Generate Crop Recommendations", "kn": "ಬೆಳೆ ಶಿಫಾರಸುಗಳನ್ನು ಪಡೆಯಿರಿ", "hi": "फसल अनुशंसाएँ प्राप्त करें"},
    "tab_recommend": {"en": "Crop Recommendations", "kn": "ಬೆಳೆ ಶಿಫಾರಸುಗಳು", "hi": "फसल अनुशंसाएँ"},
    "tab_market": {"en": "City Market Demand & Prices", "kn": "ನಗರ ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ ಮತ್ತು ದರಗಳು", "hi": "शहर बाजार मांग और मूल्य"},
    "tab_eval": {"en": "Model Evaluation", "kn": "ಮಾದರಿ ಮೌಲ್ಯಮಾಪನ", "hi": "मॉडल मूल्यांकन"},
    "tab_data": {"en": "Dataset Explorer (40 Crops)", "kn": "ಡೇಟಾಸೆಟ್ ವೀಕ್ಷಕ (40 ಬೆಳೆಗಳು)", "hi": "डेटासेट एक्सप्लोरर (40 फसलें)"},
    "final_score": {"en": "Combined Score", "kn": "ಒಟ್ಟು ಅಂಕ", "hi": "संयुक्त स्कोर"},
    "agro_prob": {"en": "Agronomic Suitability", "kn": "ಕೃಷಿ ಸೂಕ್ತತೆ", "hi": "कृषि उपयुक्तता"},
    "market_index": {"en": "City Market Demand", "kn": "ನಗರ ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ", "hi": "शहर बाजार मांग"},
    "expected_price": {"en": "Forecasted Modal Price", "kn": "ನಿರೀಕ್ಷಿತ ಮಾದರಿ ಬೆಲೆ", "hi": "अनुमानित मॉडल मूल्य"},
    "regional_badge": {"en": "Regional Specialty Crop", "kn": "ಪ್ರಾದೇಶಿಕ ವಿಶೇಷ ಬೆಳೆ", "hi": "क्षेत्रीय विशेष फसल"},
    "why_recommended": {"en": "Plain-Language AI Explanation (SHAP + City Market)", "kn": "ಸರಳ ಭಾಷೆಯ AI ವಿವರಣೆ (SHAP + ನಗರ ಮಾರುಕಟ್ಟೆ)", "hi": "सरल भाषा में AI व्याख्या (SHAP + शहर बाजार)"},
    "farming_tip": {"en": "Agronomic Advisory Tip", "kn": "ಕೃಷಿ ಸಲಹೆ", "hi": "कृषि सलाह"},
    "voice_panel_title": {"en": "AI Voice Assistant (Speak & Listen)", "kn": "AI ಧ್ವನಿ ಸಹಾಯಕ (ಮಾತನಾಡಿ ಮತ್ತು ಕೇಳಿ)", "hi": "AI वॉइस असिस्टेंट (बोलें और सुनें)"},
    "chart_scores": {"en": "Top-N Agronomic vs City Market Score", "kn": "ಟಾಪ್-N ಕೃಷಿ ಮತ್ತು ನಗರ ಮಾರುಕಟ್ಟೆ ಅಂಕ", "hi": "शीर्ष-N कृषि बनाम शहर बाजार स्कोर"},
    "chart_shap": {"en": "SHAP Feature Attribution (Top Pick)", "kn": "SHAP ವೈಶಿಷ್ಟ್ಯ ಕೊಡುಗೆ (ಮೊದಲ ಆಯ್ಕೆ)", "hi": "SHAP विशेषता योगदान (शीर्ष चयन)"},
    "chart_market_trend": {"en": "Historical & Forecasted Mandi Modal Price", "kn": "ಐತಿಹಾಸಿಕ ಮತ್ತು ನಿರೀಕ್ಷಿತ ಮಂಡಿ ಬೆಲೆ ಪ್ರವೃತ್ತಿ", "hi": "ऐतिहासिक और अनुमानित मंडी मूल्य प्रवृत्ति"},
    "privacy_notice": {
        "en": "Decision-Support Notice: Outputs combine ML classification and historical AGMARKNET-style trends across 40 crops & 9 cities as advisory guidance only. User farm inputs are not stored or retained.",
        "kn": "ಸೂಚನೆ: ಈ ಫಲಿತಾಂಶಗಳು 40 ಬೆಳೆಗಳು ಮತ್ತು 9 ನಗರಗಳ ML ಮಾದರಿ ಹಾಗೂ ಮಾರುಕಟ್ಟೆ ಪ್ರವೃತ್ತಿಗಳನ್ನು ಆಧರಿಸಿದ ಸಲಹಾ ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ. ಬಳಕೆದಾರರ ಮಾಹಿತಿಯನ್ನು ಸಂಗ್ರಹಿಸಲಾಗುವುದಿಲ್ಲ.",
        "hi": "निर्णय-सहायता सूचना: परिणाम 40 फसलों और 9 शहरों के ML तथा बाजार रुझानों पर आधारित सलाह मात्र हैं। उपयोगकर्ता का डेटा सहेजा नहीं जाता है।",
    },
    "volatility_low": {"en": "Low Volatility (Stable)", "kn": "ಕಡಿಮೆ ಏರಿಳಿತ (ಸ್ಥಿರ)", "hi": "कम अस्थिरता (स्थिर)"},
    "volatility_med": {"en": "Moderate Volatility", "kn": "ಮಧ್ಯಮ ಏರಿಳಿತ", "hi": "मध्यम अस्थिरता"},
    "volatility_high": {"en": "High Price Volatility", "kn": "ಹೆಚ್ಚಿನ ಬೆಲೆ ಏರಿಳಿತ", "hi": "उच्च मूल्य अस्थिरता"},
    "auth_login_title": {"en": "Sign in to AGROSMART", "kn": "ಆಗ್ರೋಸ್ಮಾರ್ಟ್‌ಗೆ ಲಾಗಿನ್ ಮಾಡಿ", "hi": "एग्रोस्मार्ट में लॉग इन करें"},
    "auth_login_subtitle": {
        "en": "AI-Assisted Crop Recommendation & Market Demand Platform",
        "kn": "AI ಆಧಾರಿತ ಬೆಳೆ ಶಿಫಾರಸು ಮತ್ತು ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ ವೇದಿಕೆ",
        "hi": "AI-सहायता प्राप्त फसल अनुशंसा और बाजार मांग मंच",
    },
    "auth_tab_login": {"en": "Login", "kn": "ಲಾಗಿನ್", "hi": "लॉग इन"},
    "auth_tab_signup": {"en": "Create Account", "kn": "ಖಾತೆ ತೆರೆಯಿರಿ", "hi": "खाता बनाएं"},
    "auth_username": {"en": "Username", "kn": "ಬಳಕೆದಾರರ ಹೆಸರು", "hi": "उपयोगकर्ता नाम"},
    "auth_fullname": {"en": "Full Name", "kn": "ಪೂರ್ಣ ಹೆಸರು", "hi": "पूरा नाम"},
    "auth_password": {"en": "Password", "kn": "ಪಾಸ್‌ವರ್ಡ್", "hi": "पासवर्ड"},
    "auth_confirm_password": {"en": "Confirm Password", "kn": "ಪಾಸ್‌ವರ್ಡ್ ದೃಢೀಕರಿಸಿ", "hi": "पासवर्ड की पुष्टि करें"},
    "auth_login_btn": {"en": "Login", "kn": "ಲಾಗಿನ್ ಮಾಡಿ", "hi": "लॉग इन करें"},
    "auth_signup_btn": {"en": "Create Account", "kn": "ಖಾತೆ ರಚಿಸಿ", "hi": "खाता बनाएं"},
    "auth_logout_btn": {"en": "Logout", "kn": "ಲಾಗೌಟ್", "hi": "लॉग आउट"},
    "auth_welcome_user": {"en": "Signed in as", "kn": "ಲಾಗಿನ್ ಆಗಿರುವವರು", "hi": "लॉग इन उपयोगकर्ता"},
    "auth_demo_hint": {
        "en": "Demo credentials — Username: `farmer` | Password: `agrosmart123`",
        "kn": "ಡೆಮೊ ಲಾಗಿನ್ — ಬಳಕೆದಾರರ ಹೆಸರು: `farmer` | ಪಾಸ್‌ವರ್ಡ್: `agrosmart123`",
        "hi": "डेमो लॉग इन — उपयोगकर्ता नाम: `farmer` | पासवर्ड: `agrosmart123`",
    },
    "auth_err_invalid": {
        "en": "Invalid username or password. Please try again.",
        "kn": "ತಪ್ಪು ಬಳಕೆದಾರರ ಹೆಸರು ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "hi": "अमान्य उपयोगकर्ता नाम या पासवर्ड। कृपया पुनः प्रयास करें।",
    },
    "auth_err_username": {
        "en": "Username must be at least 3 characters with no spaces.",
        "kn": "ಬಳಕೆದಾರರ ಹೆಸರು ಕನಿಷ್ಠ 3 ಅಕ್ಷರಗಳಿರಬೇಕು ಮತ್ತು ಖಾಲಿ ಜಾಗ ಇರಬಾರದು.",
        "hi": "उपयोगकर्ता नाम कम से कम 3 अक्षरों का और बिना रिक्त स्थान के होना चाहिए।",
    },
    "auth_err_fullname": {
        "en": "Please enter your full name (at least 2 characters).",
        "kn": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಪೂರ್ಣ ಹೆಸರನ್ನು ನಮೂದಿಸಿ (ಕನಿಷ್ಠ 2 ಅಕ್ಷರಗಳು).",
        "hi": "कृपया अपना पूरा नाम दर्ज करें (कम से कम 2 अक्षर)।",
    },
    "auth_err_password_short": {
        "en": "Password must be at least 6 characters long.",
        "kn": "ಪಾಸ್‌ವರ್ಡ್ ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳಿರಬೇಕು.",
        "hi": "पासवर्ड कम से कम 6 अक्षरों का होना चाहिए।",
    },
    "auth_err_password_mismatch": {
        "en": "Passwords do not match.",
        "kn": "ಪಾಸ್‌ವರ್ಡ್‌ಗಳು ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ.",
        "hi": "पासवर्ड मेल नहीं खाते।",
    },
    "auth_err_exists": {
        "en": "This username is already registered. Please choose another or log in.",
        "kn": "ಈ ಬಳಕೆದಾರರ ಹೆಸರು ಈಗಾಗಲೇ ನೋಂದಾಯಿಸಲ್ಪಟ್ಟಿದೆ. ದಯವಿಟ್ಟು ಬೇರೆ ಆಯ್ಕೆಮಾಡಿ.",
        "hi": "यह उपयोगकर्ता नाम पहले से पंजीकृत है। कृपया दूसरा चुनें या लॉग इन करें।",
    },
    "auth_msg_registered": {
        "en": "Account created successfully! Welcome to AGROSMART.",
        "kn": "ಖಾತೆ ಯಶಸ್ವಿಯಾಗಿ ರಚಿಸಲಾಗಿದೆ! ಆಗ್ರೋಸ್ಮಾರ್ಟ್‌ಗೆ ಸ್ವಾಗತ.",
        "hi": "खाता सफलतापूर्वक बन गया! एग्रोस्मार्ट में आपका स्वागत है।",
    },
    "auth_logout_title": {
        "en": "You have been logged out",
        "kn": "ನೀವು ಲಾಗೌಟ್ ಆಗಿದ್ದೀರಿ",
        "hi": "आप सफलतापूर्वक लॉग आउट हो चुके हैं",
    },
    "auth_logout_message": {
        "en": "Thank you for using AGROSMART. Your session has ended securely and no temporary farm inputs were retained.",
        "kn": "ಆಗ್ರೋಸ್ಮಾರ್ಟ್ ಬಳಸಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ ಸೆಷನ್ ಸುರಕ್ಷಿತವಾಗಿ ಮುಕ್ತಾಯಗೊಂಡಿದೆ.",
        "hi": "एग्रोस्मार्ट का उपयोग करने के लिए धन्यवाद। आपका सत्र सुरक्षित रूप से समाप्त हो गया है।",
    },
    "auth_back_to_login": {
        "en": "Log In Again",
        "kn": "ಮತ್ತೆ ಲಾಗಿನ್ ಮಾಡಿ",
        "hi": "पुनः लॉग इन करें",
    },
    "loc_card_title": {
        "en": "Easy Live Location (No Typing Needed)",
        "kn": "ಸುಲಭ ಲೈವ್ ಸ್ಥಳ (ಟೈಪ್ ಮಾಡುವ ಅಗತ್ಯವಿಲ್ಲ)",
        "hi": "आसान लाइव लोकेशन (लिखने की ज़रूरत नहीं)",
    },
    "loc_card_hint": {
        "en": "Tap the big green button to automatically find your nearest mandi and best crops.",
        "kn": "ನಿಮ್ಮ ಹತ್ತಿರದ ಮಂಡಿ ಮತ್ತು ಉತ್ತಮ ಬೆಳೆಗಳನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಹುಡುಕಲು ಹಸಿರು ಬಟನ್ ಒತ್ತಿ.",
        "hi": "अपनी सबसे नज़दीकी मंडी और सही फसल जानने के लिए बड़ा हरा बटन दबाएँ।",
    },
    "loc_btn_detect": {
        "en": "Find My Live Location",
        "kn": "ನನ್ನ ಲೈವ್ ಸ್ಥಳ ಹುಡುಕಿ",
        "hi": "मेरी लाइव लोकेशन खोजें",
    },
    "loc_btn_detecting": {
        "en": "Finding your location...",
        "kn": "ನಿಮ್ಮ ಸ್ಥಳವನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ...",
        "hi": "आपकी लोकेशन खोजी जा रही है...",
    },
    "loc_btn_speak": {
        "en": "Listen Guide",
        "kn": "ಮಾಹಿತಿ ಕೇಳಿ",
        "hi": "आवाज़ में सुनें",
    },
    "loc_status_found": {
        "en": "Nearest Mandi Detected",
        "kn": "ಹತ್ತಿರದ ಮಂಡಿ ಪತ್ತೆಯಾಗಿದೆ",
        "hi": "सबसे नज़दीकी मंडी मिली",
    },
    "loc_distance_unit": {
        "en": "km away",
        "kn": "ಕಿ.ಮೀ ದೂರದಲ್ಲಿ",
        "hi": "किमी दूर",
    },
    "loc_err_denied": {
        "en": "Location permission blocked. Tap 'Allow' in your browser or choose your city button below.",
        "kn": "ಸ್ಥಳ ಅನುಮತಿ ನಿರಾಕರಿಸಲಾಗಿದೆ. ಬ್ರೌಸರ್‌ನಲ್ಲಿ 'Allow' ಒತ್ತಿ ಅಥವಾ ಕೆಳಗಿನ ನಗರ ಬಟನ್ ಆಯ್ಕೆಮಾಡಿ.",
        "hi": "लोकेशन की अनुमति बंद है। ब्राउज़र में 'Allow' दबाएँ या नीचे अपना शहर चुनें।",
    },
    "loc_err_unavailable": {
        "en": "GPS signal unavailable. Turn on phone Location / GPS or tap your city below.",
        "kn": "GPS ಸಿಗ್ನಲ್ ಲಭ್ಯವಿಲ್ಲ. ಫೋನ್‌ನಲ್ಲಿ Location/GPS ಆನ್ ಮಾಡಿ ಅಥವಾ ಕೆಳಗಿನ ನಗರವನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
        "hi": "GPS सिग्नल उपलब्ध नहीं है। फ़ोन में Location/GPS चालू करें या नीचे अपना शहर चुनें।",
    },
    "loc_err_timeout": {
        "en": "Location check took too long. Please try again outdoors or tap your city below.",
        "kn": "ಸ್ಥಳ ಹುಡುಕಲು ಹೆಚ್ಚು ಸಮಯ ಹಿಡಿಯಿತು. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ ಅಥವಾ ಕೆಳಗಿನ ನಗರ ಆಯ್ಕೆಮಾಡಿ.",
        "hi": "लोकेशन मिलने में समय लगा। कृपया दोबारा कोशिश करें या नीचे अपना शहर चुनें।",
    },
    "loc_err_unsupported": {
        "en": "Your browser does not support GPS location. Please tap your city button below.",
        "kn": "ನಿಮ್ಮ ಬ್ರೌಸರ್ GPS ಸ್ಥಳವನ್ನು ಬೆಂಬಲಿಸುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಕೆಳಗಿನ ನಗರ ಬಟನ್ ಒತ್ತಿ.",
        "hi": "आपका ब्राउज़र GPS लोकेशन सपोर्ट नहीं करता। कृपया नीचे अपना शहर चुनें।",
    },
    "loc_quick_pick_title": {
        "en": "Or tap your nearby city directly (no GPS needed)",
        "kn": "ಅಥವಾ ನಿಮ್ಮ ಹತ್ತಿರದ ನಗರವನ್ನು ನೇರವಾಗಿ ಒತ್ತಿ (GPS ಅಗತ್ಯವಿಲ್ಲ)",
        "hi": "या सीधे अपने पास के शहर पर टैप करें (GPS ज़रूरी नहीं)",
    },
    "loc_privacy_note": {
        "en": "Your live GPS stays on your device only — matched locally to the nearest mandi.",
        "kn": "ನಿಮ್ಮ ಲೈವ್ GPS ನಿಮ್ಮ ಸಾಧನದಲ್ಲೇ ಇರುತ್ತದೆ — ಹತ್ತಿರದ ಮಂಡಿಯನ್ನು ಇಲ್ಲಿಯೇ ಹೊಂದಿಸಲಾಗುತ್ತದೆ.",
        "hi": "आपका लाइव GPS सिर्फ़ आपके डिवाइस पर रहता है — नज़दीकी मंडी यहीं मिलान की जाती है।",
    },
    "loc_map_expander": {
        "en": "View My Live Location & Nearest Mandi on Map",
        "kn": "ನನ್ನ ಲೈವ್ ಸ್ಥಳ ಮತ್ತು ಹತ್ತಿರದ ಮಂಡಿಯನ್ನು ನಕ್ಷೆಯಲ್ಲಿ ನೋಡಿ",
        "hi": "नक्शे पर मेरी लाइव लोकेशन और नज़दीकी मंडी देखें",
    },
    "loc_accuracy_label": {
        "en": "GPS Accuracy",
        "kn": "GPS ನಿಖರತೆ",
        "hi": "GPS सटीकता",
    },
}


def t(key: str, lang: str = "en") -> str:
    """Translate a UI string key."""
    entry = UI_STRINGS.get(key)
    if not entry:
        return key
    return entry.get(lang, entry.get("en", key))


def translate_crop(crop_id: str, lang: str = "en") -> str:
    """Translate a canonical crop ID."""
    entry = CROP_NAMES.get(crop_id.lower())
    if not entry:
        return crop_id.title()
    return entry.get(lang, entry.get("en", crop_id.title()))


def translate_market(market_id: str, lang: str = "en") -> str:
    """Translate a regional market/city name."""
    entry = MARKET_NAMES.get(market_id)
    if not entry:
        return market_id
    return entry.get(lang, entry.get("en", market_id))


def translate_feature(feat: str, lang: str = "en") -> str:
    """Translate a feature identifier."""
    entry = FEATURE_LABELS.get(feat)
    if not entry:
        return feat
    return entry.get(lang, entry.get("en", feat))


def get_farming_tip(crop_id: str, lang: str = "en") -> str:
    """Get a localized agronomic tip for a crop."""
    tip = FARMING_TIPS.get(crop_id.lower(), DEFAULT_TIP)
    return tip.get(lang, tip.get("en", DEFAULT_TIP["en"]))


def format_plain_explanation(
    crop_id: str,
    market: str,
    positive_drivers: list[tuple[str, float, float]],
    negative_drivers: list[tuple[str, float, float]],
    agro_prob: float,
    market_index: float,
    forecast_price: float,
    volatility_key: str,
    lang: str = "en",
) -> str:
    """Build a plain-language explanation combining SHAP soil/weather drivers and city market trends."""
    crop_label = translate_crop(crop_id, lang)
    market_label = translate_market(market, lang)
    vol_label = t(volatility_key, lang)

    pos_text = ", ".join(
        f"{translate_feature(feat, lang)} ({val:.1f})"
        for feat, val, _ in positive_drivers[:3]
    )
    neg_text = ", ".join(
        f"{translate_feature(feat, lang)} ({val:.1f})"
        for feat, val, _ in negative_drivers[:1]
    )

    if lang == "kn":
        msg = (
            f"**{crop_label}** ಬೆಳೆಗೆ **{agro_prob * 100:.1f}%** ಕೃಷಿ ಸೂಕ್ತತೆ ಕಂಡುಬಂದಿದೆ. "
            f"ಮುಖ್ಯ ಪೂರಕ ಅಂಶಗಳು: **{pos_text}**. "
            f"**{market_label}** ಮಂಡಿಯಲ್ಲಿ ಮಾರುಕಟ್ಟೆ ಬೇಡಿಕೆ ಸೂಚ್ಯಂಕ **{market_index:.2f}/1.00** ({vol_label}) "
            f"ಮತ್ತು ನಿರೀಕ್ಷಿತ ಮಾದರಿ ಬೆಲೆ **₹{forecast_price:,.0f}/ಕ್ವಿಂಟಾಲ್** ಆಗಿದೆ."
        )
        if neg_text:
            msg += f" ಗಮನಿಸಬೇಕಾದ ಅಂಶ: {neg_text} ಸ್ವಲ್ಪ ಕಡಿಮೆ ಹೊಂದಾಣಿಕೆಯಲ್ಲಿದೆ."
        return msg

    if lang == "hi":
        msg = (
            f"**{crop_label}** के लिए कृषि उपयुक्तता **{agro_prob * 100:.1f}%** है। "
            f"प्रमुख सहायक कारक: **{pos_text}**। "
            f"**{market_label}** मंडी में बाजार मांग सूचकांक **{market_index:.2f}/1.00** ({vol_label}) "
            f"और अनुमानित मॉडल मूल्य **₹{forecast_price:,.0f}/क्विंटल** है।"
        )
        if neg_text:
            msg += f" ध्यान दें: {neg_text} का प्रभाव थोड़ा कम अनुकूल रहा।"
        return msg

    msg = (
        f"**{crop_label}** shows **{agro_prob * 100:.1f}%** agronomic suitability, driven positively by "
        f"**{pos_text}**. In **{market_label}** mandi, it holds a market demand index of "
        f"**{market_index:.2f}/1.00** ({vol_label}) with a forecasted modal price of **₹{forecast_price:,.0f}/quintal**."
    )
    if neg_text:
        msg += f" Minor limiting factor: {neg_text}."
    return msg


def build_voice_summary(
    market: str,
    recommendations: list[dict],
    lang: str = "en",
) -> str:
    """Create a clean, natural spoken script for the AI Voice Assistant."""
    city_label = translate_market(market, lang)
    if not recommendations:
        return ""

    top = recommendations[0]
    others = ", ".join(r["crop_name"] for r in recommendations[1:])

    if lang == "kn":
        script = (
            f"{city_label} ನಗರಕ್ಕೆ ಆಗ್ರೋಸ್ಮಾರ್ಟ್ AI ಶಿಫಾರಸು. "
            f"ಮೊದಲ ಆಯ್ಕೆ {top['crop_name']}. "
            f"ಇದರ ಒಟ್ಟು ಅಂಕ ಶೇಕಡಾ {top['combined_score'] * 100:.0f}, "
            f"ಕೃಷಿ ಸೂಕ್ತತೆ ಶೇಕಡಾ {top['agronomic_probability'] * 100:.0f}, "
            f"ಮತ್ತು ನಿರೀಕ್ಷಿತ ಮಂಡಿ ಬೆಲೆ ಕ್ವಿಂಟಾಲ್‌ಗೆ {top['forecast_modal_price']:.0f} ರೂಪಾಯಿ. "
        )
        if others:
            script += f"ಇತರ ಉತ್ತಮ ಬೆಳೆಗಳು: {others}. "
        script += f"ಕೃಷಿ ಸಲಹೆ: {top['farming_tip']}"
        return script

    if lang == "hi":
        script = (
            f"{city_label} शहर के लिए एग्रोस्मार्ट AI अनुशंसा। "
            f"शीर्ष फसल {top['crop_name']} है। "
            f"इसका संयुक्त स्कोर {top['combined_score'] * 100:.0f} प्रतिशत, "
            f"कृषि उपयुक्तता {top['agronomic_probability'] * 100:.0f} प्रतिशत, "
            f"और अनुमानित मंडी मूल्य {top['forecast_modal_price']:.0f} रुपये प्रति क्विंटल है। "
        )
        if others:
            script += f"अन्य प्रमुख फसलें: {others}। "
        script += f"कृषि सलाह: {top['farming_tip']}"
        return script

    script = (
        f"AgroSmart AI recommendation for {city_label}. "
        f"The top recommended crop is {top['crop_name']}, "
        f"with a combined score of {top['combined_score'] * 100:.0f} percent, "
        f"agronomic suitability of {top['agronomic_probability'] * 100:.0f} percent, "
        f"and a forecasted mandi modal price of {top['forecast_modal_price']:.0f} rupees per quintal. "
    )
    if others:
        script += f"Other top options are {others}. "
    script += f"Farming tip: {top['farming_tip']}"
    return script


def build_location_voice_message(
    city: str,
    distance_km: float,
    lang: str = "en",
) -> str:
    """Create a friendly spoken announcement when live GPS detects the nearest mandi."""
    city_label = translate_market(city, lang)
    dist_int = max(0, round(distance_km))

    if lang == "kn":
        return (
            f"ನಿಮ್ಮ ಹತ್ತಿರದ ಮಂಡಿ {city_label}. "
            f"ಇದು ಸುಮಾರು {dist_int} ಕಿಲೋಮೀಟರ್ ದೂರದಲ್ಲಿದೆ. "
            f"ನಿಮ್ಮ ಪ್ರದೇಶಕ್ಕೆ ಉತ್ತಮ ಬೆಳೆ ಶಿಫಾರಸುಗಳನ್ನು ತೋರಿಸಲಾಗುತ್ತಿದೆ."
        )
    if lang == "hi":
        return (
            f"आपकी सबसे नज़दीकी मंडी {city_label} है। "
            f"यह लगभग {dist_int} किलोमीटर दूर है। "
            f"आपके क्षेत्र के लिए सबसे अच्छी फसल अनुशंसाएँ दिखाई जा रही हैं।"
        )
    return (
        f"Your nearest mandi is {city_label}, about {dist_int} kilometers away. "
        f"Updating your soil, weather, and best crop recommendations now."
    )
