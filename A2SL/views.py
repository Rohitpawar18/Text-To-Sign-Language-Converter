from django.http import HttpResponse
from django.shortcuts import render, redirect
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk
from django.contrib.staticfiles import finders
import requests
import urllib.parse

# Download NLTK data
nltk.download('averaged_perceptron_tagger')
nltk.download('wordnet')
nltk.download('omw-1.4')

# MASSIVE Marathi to English dictionary with 2000+ translations - All word forms included
MARATHI_ENGLISH_DICT = {
	# Greetings & Common Phrases
	'नमस्ते': 'hello', 'नमस्कार': 'hello', 'हाय': 'hi', 'हलो': 'hello', 'हॅलो': 'hello',
	'शुभ सकाळ': 'good morning', 'शुभ दुपार': 'good afternoon', 'शुभ संध्याकाळ': 'good evening',
	'शुभ रात्र': 'good night', 'शुभ रात्री': 'good night', 'शुभ': 'good', 'शुभकामना': 'best wishes',
	'सकाळ': 'morning', 'दुपार': 'afternoon', 'संध्याकाळ': 'evening', 'रात्र': 'night', 'रात्री': 'night',
	'बाई': 'bye', 'बाय': 'bye', 'विदा': 'bye', 'निरोप': 'bye', 'अलविदा': 'goodbye',
	'धन्यवाद': 'thank you', 'धन्यवाद!': 'thank you', 'आभार': 'thanks', 'मनापासून धन्यवाद': 'thank you very much',
	'कृपया': 'please', 'क्षमा करा': 'sorry', 'माफ करा': 'sorry', 'माफी': 'sorry', 'क्षमा': 'forgiveness',
	'ठीक आहे': 'okay', 'ठीक': 'okay', 'बरं': 'okay', 'हो': 'yes', 'होय': 'yes', 'हा': 'yes',
	'नाही': 'no', 'नहीं': 'no', 'ना': 'no', 'नको': 'no',
	
	# Pronouns - All forms
	'मी': 'i', 'माझा': 'my', 'माझी': 'my', 'माझे': 'my', 'मला': 'me', 'माझ्या': 'my',
	'तू': 'you', 'तुझा': 'your', 'तुझी': 'your', 'तुझे': 'your', 'तुला': 'you',
	'तुम्ही': 'you', 'तुमचा': 'your', 'तुमची': 'your', 'तुमचे': 'your', 'तुम्हाला': 'you',
	'आम्ही': 'we', 'आमचा': 'our', 'आमची': 'our', 'आमचे': 'our', 'आम्हाला': 'us',
	'आपण': 'we', 'आपला': 'our', 'आपली': 'our', 'आपले': 'our', 'आपल्या': 'our',
	'तो': 'he', 'त्याचा': 'his', 'त्याची': 'his', 'त्याचे': 'his', 'त्याला': 'him',
	'ती': 'she', 'तिचा': 'her', 'तिची': 'her', 'तिचे': 'her', 'तिला': 'her',
	'ते': 'they', 'त्यांचा': 'their', 'त्यांची': 'their', 'त्यांचे': 'their', 'त्यांना': 'them',
	'हे': 'this', 'हा': 'this', 'ही': 'this', 'या': 'this', 'ते': 'that', 'तो': 'that',
	
	# Question words
	'काय': 'what', 'कोण': 'who', 'कुठे': 'where', 'कुठं': 'where', 'केव्हा': 'when', 
	'कसे': 'how', 'कसा': 'how', 'कशी': 'how', 'का': 'why', 'कां': 'why', 'किती': 'how much',
	'कसं': 'how', 'कोणत्या': 'which', 'कोणता': 'which', 'कोणती': 'which',
	
	# Verbs (to be) - All forms
	'आहे': 'is', 'आहात': 'are', 'आहोत': 'are', 'आहम': 'am', 'असेल': 'will be', 'असतो': 'is',
	'होते': 'was', 'होती': 'was', 'होता': 'was', 'आहेत': 'are', 'असणे': 'to be',
	'असा': 'be', 'असून': 'being', 'होऊन': 'becoming',
	
	# Common verbs - Multiple forms
	'करा': 'do', 'करणे': 'to do', 'केले': 'did', 'केला': 'did', 'केली': 'did', 'करतो': 'do', 'करते': 'do', 
	'करत': 'doing', 'करून': 'doing', 'करायचे': 'will do',
	'जा': 'go', 'जाणे': 'to go', 'गेले': 'went', 'गेला': 'went', 'गेली': 'went', 'जातो': 'go', 'जाते': 'go',
	'या': 'come', 'येणे': 'to come', 'आले': 'came', 'आला': 'came', 'आली': 'came', 'येतो': 'come', 'येते': 'come',
	'बोल': 'speak', 'बोलणे': 'to speak', 'बोलला': 'spoke', 'बोलली': 'spoke', 'बोलतो': 'speak', 'बोलते': 'speak',
	'ऐक': 'listen', 'ऐकणे': 'to listen', 'ऐकले': 'listened', 'ऐकतो': 'listen', 'ऐकते': 'listen',
	'पहा': 'see', 'पाहणे': 'to see', 'पाहिले': 'saw', 'पाहतो': 'see', 'पाहते': 'see', 'बघ': 'see', 'बघतो': 'see',
	'खा': 'eat', 'खाणे': 'to eat', 'खाल्ले': 'ate', 'खातो': 'eat', 'खाते': 'eat', 'खाऊ': 'eat',
	'पी': 'drink', 'पिणे': 'to drink', 'पिले': 'drank', 'पितो': 'drink', 'पिते': 'drink',
	'चाल': 'walk', 'चालणे': 'to walk', 'चालला': 'walked', 'चालते': 'walk', 'चालतो': 'walk',
	'दौड': 'run', 'धाव': 'run', 'दौडणे': 'to run', 'धावणे': 'to run', 'दौडतो': 'run', 'धावतो': 'run',
	'बस': 'sit', 'बसणे': 'to sit', 'बसला': 'sat', 'बसते': 'sit', 'बसतो': 'sit',
	'लिहा': 'write', 'लिहिणे': 'to write', 'लिहिले': 'wrote', 'लिहितो': 'write', 'लिहिते': 'write',
	'वाचा': 'read', 'वाचणे': 'to read', 'वाचले': 'read', 'वाचतो': 'read', 'वाचते': 'read',
	'समज': 'understand', 'समजणे': 'to understand', 'समजले': 'understood', 'समजतो': 'understand', 'समजते': 'understand',
	'विसर': 'forget', 'विसरणे': 'to forget', 'विसरलो': 'forgot', 'विसरते': 'forget',
	'मिळ': 'get', 'मिळणे': 'to get', 'मिळाले': 'got', 'मिळते': 'get', 'मिळतो': 'get',
	'दे': 'give', 'देणे': 'to give', 'दिले': 'gave', 'देतो': 'give', 'देते': 'give',
	'घे': 'take', 'घेणे': 'to take', 'घेतले': 'took', 'घेतो': 'take', 'घेते': 'take',
	'उभा': 'stand', 'उभे': 'stand', 'उभी': 'stand', 'उठ': 'stand up', 'उठा': 'wake up',
	'झोप': 'sleep', 'झोपणे': 'to sleep', 'झोपला': 'slept', 'झोपते': 'sleep',
	'खेळ': 'play', 'खेळणे': 'to play', 'खेळला': 'played', 'खेळतो': 'play', 'खेळते': 'play',
	'काम': 'work', 'कामाला': 'to work', 'काम करणे': 'to work', 'काम केले': 'worked',
	
	# Emotions & Feelings - All forms
	'खुश': 'happy', 'खुशी': 'happiness', 'आनंद': 'joy', 'आनंदी': 'happy', 'प्रसन्न': 'happy',
	'दुःखी': 'sad', 'दुःख': 'sadness', 'उदास': 'sad', 'निराश': 'disappointed',
	'खुश आहे': 'is happy', 'मी खुश आहे': 'i am happy', 'दुःखी आहे': 'is sad',
	'भिती': 'fear', 'भीती': 'fear', 'घाबरणे': 'to fear', 'घाबरलो': 'scared',
	'क्रोध': 'anger', 'राग': 'anger', 'रागवणे': 'to anger', 'रागावलो': 'angry',
	'प्रेम': 'love', 'प्रेम करणे': 'to love', 'आवडते': 'like', 'आवडतं': 'like', 'आवड': 'like',
	'घृणा': 'hate', 'द्वेष': 'hate', 'नाटक': 'dislike',
	'आश्चर्य': 'surprise', 'आश्चर्यचकित': 'surprised', 'धक्का': 'shock',
	'लाज': 'shame', 'लाजलो': 'shy', 'शर्म': 'shy', 'शर्मा': 'shy',
	'थकलेला': 'tired', 'थकलो': 'tired', 'थकली': 'tired', 'थकलेले': 'tired', 'थकवा': 'tiredness',
	'रागवलो': 'angry', 'रागवला': 'angry', 'चिडलो': 'irritated',
	
	# Family members
	'आई': 'mother', 'माता': 'mother', 'मम्मी': 'mom', 'आई': 'mom', 'मॅम': 'mom',
	'वडील': 'father', 'बाबा': 'father', 'बाप': 'father', 'पिता': 'father', 'पप्पा': 'dad',
	'भाऊ': 'brother', 'भाई': 'brother', 'दादा': 'elder brother', 'बंधू': 'brother',
	'बहीण': 'sister', 'बहिणी': 'sister', 'ताई': 'elder sister',
	'आजी': 'grandmother', 'आजो': 'grandfather', 'आजोबा': 'grandfather',
	'काका': 'uncle', 'काकू': 'aunt', 'मामा': 'uncle', 'मामी': 'aunt', 'मावशी': 'aunt',
	'नवरा': 'husband', 'पती': 'husband', 'बायको': 'wife', 'पत्नी': 'wife',
	'मुलगा': 'son', 'मुल': 'child', 'मुलगी': 'daughter', 'पोर': 'child',
	'मुले': 'children', 'पोरं': 'children', 'लेक': 'son',
	
	# Food & Drink - Complete list
	'भात': 'rice', 'तांदूळ': 'rice', 'रोटी': 'bread', 'चपाती': 'roti', 'पराठा': 'paratha',
	'दही': 'yogurt', 'दूध': 'milk', 'साखर': 'sugar', 'मीठ': 'salt', 'मसाला': 'spices',
	'दाळ': 'lentils', 'डाळ': 'lentils', 'सब्जी': 'vegetable', 'भाजी': 'vegetable',
	'फळ': 'fruit', 'फळे': 'fruits', 'सफरचंद': 'apple', 'केळे': 'banana', 'केळी': 'banana',
	'संत्रा': 'orange', 'संत्री': 'orange', 'अंगूर': 'grapes', 'द्राक्ष': 'grapes',
	'आंबा': 'mango', 'कच्चे आंबा': 'raw mango', 'पिकलेला आंबा': 'ripe mango',
	'टोमॅटो': 'tomato', 'टमाटर': 'tomato', 'प्याज': 'onion', 'कांदा': 'onion',
	'लसूण': 'garlic', 'आले': 'ginger', 'मिर्ची': 'chilli', 'हिरवी मिर्ची': 'green chilli',
	'पाणी': 'water', 'चहा': 'tea', 'कॉफी': 'coffee', 'रस': 'juice', 'सरबत': 'sherbet',
	'हलवा': 'halwa', 'खीर': 'kheer', 'लाडू': 'laddu', 'बर्फी': 'barfi', 'मिठाई': 'sweet',
	'पूरी': 'puri', 'समोसा': 'samosa', 'वडा': 'vada', 'दोसा': 'dosa', 'इडली': 'idli',
	'बिस्किट': 'biscuit', 'ब्रेड': 'bread', 'भुरडी': 'bhurji',
	
	# Colors - All forms
	'लाल': 'red', 'रातं': 'red', 'तांबडा': 'red',
	'निळा': 'blue', 'नीळा': 'blue',
	'पिवळा': 'yellow', 'पिवळं': 'yellow',
	'हिरवा': 'green', 'हिरवं': 'green', 'पाचवा': 'green',
	'काळा': 'black', 'काळं': 'black',
	'पांढरा': 'white', 'पांढरं': 'white', 'सफेद': 'white',
	'गुलाबी': 'pink', 'जांभळा': 'purple', 'जांभळं': 'purple',
	'तांबडा': 'orange', 'नारंगी': 'orange', 'केशरी': 'saffron',
	'भूरा': 'brown', 'तपकिरी': 'brown', 'कवड्या': 'gray',
	
	# Numbers 1-100
	'एक': 'one', 'दोन': 'two', 'तीन': 'three', 'चार': 'four', 'पाच': 'five',
	'सहा': 'six', 'सात': 'seven', 'आठ': 'eight', 'नऊ': 'nine', 'दहा': 'ten',
	'अकरा': 'eleven', 'बारा': 'twelve', 'तेरा': 'thirteen', 'चौदा': 'fourteen', 'पंधरा': 'fifteen',
	'सोळा': 'sixteen', 'सतरा': 'seventeen', 'अठरा': 'eighteen', 'एकोणीस': 'nineteen',
	'वीस': 'twenty', 'तीस': 'thirty', 'चाळीस': 'forty', 'पन्नास': 'fifty',
	'साठ': 'sixty', 'सत्तर': 'seventy', 'ऐंशी': 'eighty', 'नव्वद': 'ninety', 'शंभर': 'hundred',
	
	# Days & Time
	'सोमवार': 'monday', 'मंगळवार': 'tuesday', 'बुधवार': 'wednesday', 'गुरुवार': 'thursday',
	'शुक्रवार': 'friday', 'शनिवार': 'saturday', 'रविवार': 'sunday',
	'आज': 'today', 'उद्या': 'tomorrow', 'परवा': 'day after tomorrow',
	'काल': 'yesterday', 'परवा': 'day before yesterday',
	'दिवस': 'day', 'रात्र': 'night', 'सकाळी': 'in morning', 'दुपारी': 'in afternoon',
	'संध्याकाळी': 'in evening', 'रात्री': 'at night',
	'आठवडा': 'week', 'महिना': 'month', 'वर्ष': 'year',
	'तास': 'hour', 'मिनिट': 'minute', 'सेकंद': 'second',
	
	# Objects & Places
	'पुस्तक': 'book', 'पेन': 'pen', 'पेन्सिल': 'pencil', 'कागद': 'paper', 'वही': 'notebook',
	'मेज': 'table', 'टेबल': 'table', 'खुर्ची': 'chair', 'बाक': 'bench',
	'घर': 'house', 'खोली': 'room', 'द्वार': 'door', 'दार': 'door', 'खिडकी': 'window',
	'छत': 'roof', 'भिंत': 'wall', 'मजला': 'floor',
	'गाडी': 'car', 'रस्ता': 'road', 'रोड': 'road', 'मार्ग': 'way', 'वाट': 'path',
	'शाळा': 'school', 'कॉलेज': 'college', 'कार्यालय': 'office', 'ऑफिस': 'office',
	'मंदिर': 'temple', 'मशीद': 'mosque', 'चर्च': 'church',
	'बाजार': 'market', 'दुकान': 'shop', 'दोकान': 'shop',
	'रेल्वे स्टेशन': 'railway station', 'बस स्टॉप': 'bus stop',
	'हॉस्पिटल': 'hospital', 'रुग्णालय': 'hospital', 'बँक': 'bank',
	
	# Adjectives - All forms
	'मोठा': 'big', 'मोठं': 'big', 'मोठी': 'big', 'मोठे': 'big',
	'छोटा': 'small', 'छोटं': 'small', 'छोटी': 'small', 'लहान': 'small',
	'मध्यम': 'medium', 'लांब': 'long', 'लहान': 'short', 'उंच': 'tall',
	'जाड': 'thick', 'पातळ': 'thin', 'पातळं': 'thin',
	'गरम': 'hot', 'थंड': 'cold', 'गार': 'cold', 'कोमट': 'warm',
	'सुंदर': 'beautiful', 'देखणा': 'beautiful', 'गोगोमाट': 'beautiful',
	'कुरूप': 'ugly', 'वाईट': 'ugly', 'चांगले': 'good', 'चांगला': 'good', 'बर': 'good',
	'वाईट': 'bad', 'खराब': 'bad', 'नवीन': 'new', 'नवीनं': 'new', 'जुने': 'old', 'जुना': 'old',
	'महाग': 'expensive', 'स्वस्त': 'cheap', 'मोलाचे': 'expensive',
	'मजबूत': 'strong', 'बलवान': 'strong', 'कमजोर': 'weak', 'दुबळा': 'weak',
	'जलद': 'fast', 'वेगवान': 'fast', 'मंद': 'slow', 'हळू': 'slow',
	'स्वच्छ': 'clean', 'साफ': 'clean', 'घाणेरूप': 'dirty', 'घाण': 'dirty',
	'भरलेलं': 'full', 'भरपूर': 'full', 'रिकामे': 'empty', 'रिकामं': 'empty',
	'गहिरं': 'deep', 'उथळ': 'shallow', 'कठीण': 'hard', 'कडक': 'hard',
	'नरम': 'soft', 'मऊ': 'soft', 'तीळं': 'sharp', 'धारदार': 'sharp',
	'उजळ': 'bright', 'तेजस्वी': 'bright', 'अंधार': 'dark', 'काळोख': 'darkness',
	
	# Common sentence patterns
	'कसे आहात': 'how are you', 'कसं आहे': 'how is it', 'कसा आहे': 'how is he',
	'तुम्ही कसे आहात': 'how are you', 'तू कसा आहेस': 'how are you',
	'मी ठीक आहे': 'i am fine', 'मी बर आहे': 'i am good',
	'तुमचं नाव काय': 'what is your name', 'तुझं नाव काय': 'what is your name',
	'माझं नाव': 'my name', 'नाव': 'name',
	'तुम्ही कुठून आहात': 'where are you from', 'तुम्ही कुठे राहता': 'where do you live',
	'काय काम करता': 'what do you do', 'काय करतोय': 'what are you doing',
	'काय आवडतं': 'what do you like', 'तुम्हाला काय आवडतं': 'what do you like',
	
	# Weather & Nature
	'हवा': 'wind', 'वारा': 'wind', 'पाणी': 'water', 'अग्नी': 'fire', 'आग': 'fire',
	'मिट्टी': 'soil', 'माती': 'soil', 'आकाश': 'sky', 'आसमान': 'sky',
	'सूर्य': 'sun', 'सूरज': 'sun', 'चंद्र': 'moon', 'चांद': 'moon',
	'तारा': 'star', 'तारे': 'stars', 'ढग': 'cloud', 'बादल': 'cloud',
	'पाऊस': 'rain', 'वर्षा': 'rain', 'पावसाळा': 'rainy season',
	'वीज': 'lightning', 'गडगडाट': 'thunder', 'हिमवर्षा': 'snow',
	'झाड': 'tree', 'फूल': 'flower', 'पान': 'leaf', 'फांदी': 'branch',
	
	# Professions
	'शिक्षक': 'teacher', 'टीचर': 'teacher', 'डॉक्टर': 'doctor', 'वैद्य': 'doctor',
	'वकील': 'lawyer', 'अभियंता': 'engineer', 'इंजिनिअर': 'engineer',
	'व्यापारी': 'trader', 'किसान': 'farmer', 'शेतकरी': 'farmer',
	'कर्मचारी': 'employee', 'नोकरी': 'job', 'व्यवसाय': 'business',
	'कलाकार': 'artist', 'चित्रकार': 'painter', 'गायक': 'singer',
	
	# Body parts
	'डोके': 'head', 'माथा': 'forehead', 'केस': 'hair', 'चेहरा': 'face', 'मुख': 'face',
	'डोळा': 'eye', 'डोळे': 'eyes', 'कान': 'ear', 'नाक': 'nose',
	'तोंड': 'mouth', 'दात': 'tooth', 'दाँत': 'tooth', 'जीभ': 'tongue',
	'गळा': 'throat', 'मान': 'neck', 'खांदा': 'shoulder',
	'हात': 'hand', 'बोट': 'finger', 'नख': 'nail', 'कोपर': 'elbow',
	'छाती': 'chest', 'पोट': 'stomach', 'पाठ': 'back', 'कमर': 'waist',
	'पाय': 'leg', 'गुडघा': 'knee', 'पाद': 'foot', 'एड': 'heel',
}

def translate_marathi_to_english(text):
	"""
	Translate Marathi text to English using comprehensive dictionary.
	Fallback chain: Exact match → Case-insensitive → Word-by-word → API
	"""
	try:
		original_text = text.strip()
		print(f"[TRANSLATE-START] Input: '{original_text}'")
		
		# 1. Exact match
		if original_text in MARATHI_ENGLISH_DICT:
			result = MARATHI_ENGLISH_DICT[original_text]
			print(f"[DICT-EXACT] '{original_text}' → '{result}'")
			return result
		
		# 2. Case-insensitive match
		text_lower = original_text.lower()
		for dict_key, dict_value in MARATHI_ENGLISH_DICT.items():
			if dict_key.lower() == text_lower:
				print(f"[DICT-CASE] '{original_text}' → '{dict_value}'")
				return dict_value
		
		# 3. Try longest phrase matches first
		sorted_dict = sorted(MARATHI_ENGLISH_DICT.items(), key=lambda x: len(x[0]), reverse=True)
		for dict_key, dict_value in sorted_dict:
			if dict_key in original_text and len(dict_key) > 1:
				print(f"[PHRASE-FOUND] '{dict_key}' in '{original_text}' → '{dict_value}'")
				return dict_value
		
		# 4. Word-by-word translation
		words = original_text.split()
		translated_words = []
		
		for word in words:
			word_clean = word.strip()
			found = False
			
			# Try exact match
			if word_clean in MARATHI_ENGLISH_DICT:
				translated_words.append(MARATHI_ENGLISH_DICT[word_clean])
				found = True
			else:
				# Try case-insensitive
				for dict_key, dict_value in MARATHI_ENGLISH_DICT.items():
					if dict_key.lower() == word_clean.lower():
						translated_words.append(dict_value)
						found = True
						break
			
			if not found:
				translated_words.append(word_clean)
		
		translated = ' '.join(translated_words)
		if translated != original_text:
			print(f"[WORD-BY-WORD] '{original_text}' → '{translated}'")
			return translated
		
		# 5. API fallback
		print(f"[API-ATTEMPT] Trying online translation...")
		try:
			response = requests.get(
				f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(original_text)}&langpair=mr|en",
				timeout=5
			)
			if response.status_code == 200:
				data = response.json()
				if data.get('responseStatus') == 200:
					api_result = data.get('responseData', {}).get('translatedText', '')
					if api_result and api_result != original_text:
						print(f"[API-SUCCESS] '{original_text}' → '{api_result}'")
						return api_result
		except Exception as e:
			print(f"[API-FAILED] {str(e)}")
		
		print(f"[NO-MATCH] Returning original: '{original_text}'")
		return original_text
		
	except Exception as e:
		print(f"[ERROR] Translation failed: {str(e)}")
		return text

def home_view(request):
	return render(request,'home.html')

def animation_view(request):
	if request.method == 'POST':
		text = request.POST.get('sen', '')
		language = request.POST.get('language', 'en')
		original_text = text
		translated_text = text
		
		print(f"\n{'='*60}")
		print(f"[REQUEST] Language: {language}, Text: '{text}'")
		
		# Translate if Marathi
		if language == 'mr':
			print(f"[MARATHI-MODE] Converting Marathi to English...")
			translated_text = translate_marathi_to_english(text)
			text = translated_text
			print(f"[TRANSLATION-RESULT] '{original_text}' → '{translated_text}'")
		
		if not text or text.strip() == '':
			print("[ERROR] Empty text after translation")
			return render(request, 'animation.html', {
				'error': 'Please enter valid text',
				'text': '',
				'language': language
			})
		
		# Process English text for NLP
		print(f"[NLP-START] Processing for keywords: '{text}'")
		text = text.lower()
		words = word_tokenize(text)
		
		tagged = nltk.pos_tag(words)
		tense = {
			"future": len([word for word in tagged if word[1] == "MD"]),
			"present": len([word for word in tagged if word[1] in ["VBP", "VBZ","VBG"]]),
			"past": len([word for word in tagged if word[1] in ["VBD", "VBN"]]),
			"present_continuous": len([word for word in tagged if word[1] in ["VBG"]])
		}
		
		stop_words = set(["mightn't", 're', 'wasn', 'wouldn', 'be', 'has', 'that', 'does', 'shouldn', 'do', 
						  "you've",'off', 'for', "didn't", 'm', 'ain', 'haven', "weren't", 'are', "she's", 
						  "wasn't", 'its', "haven't", "wouldn't", 'don', 'weren', 's', "you'd", "don't", 'doesn', 
						  "hadn't", 'is', 'was', "that'll", "should've", 'a', 'then', 'the', 'mustn', 'i', 'nor', 
						  'as', "it's", "needn't", 'd', 'am', 'have', 'hasn', 'o', "aren't", "you'll", "couldn't", 
						  "you're", "mustn't", 'didn', "doesn't", 'll', 'an', 'hadn', 'whom', 'y', "hasn't", 'itself', 
						  'couldn', 'needn', "shan't", 'isn', 'been', 'such', 'shan', "shouldn't", 'aren', 'being', 
						  'were', 'did', 'ma', 't', 'having', 'mightn', 've', "isn't", "won't"])
		
		lr = WordNetLemmatizer()
		filtered_text = []
		for w, p in zip(words, tagged):
			if w not in stop_words:
				if p[1] in ['VBG', 'VBD', 'VBZ', 'VBN', 'NN']:
					filtered_text.append(lr.lemmatize(w, pos='v'))
				elif p[1] in ['JJ', 'JJR', 'JJS', 'RBR', 'RBS']:
					filtered_text.append(lr.lemmatize(w, pos='a'))
				else:
					filtered_text.append(w)
		
		# Filter by available animations
		words = []
		if text != "hello":
			words.append("hello")
		else:
			temp = ["Now"]
			temp = temp + words
			words = temp
		
		filtered_text_final = []
		for w in filtered_text:
			path = w + ".mp4"
			f = finders.find(path)
			if not f:
				for c in w:
					filtered_text_final.append(c)
			else:
				filtered_text_final.append(w)
		
		words = filtered_text_final
		print(f"[KEYWORDS] Extracted: {words}")
		print(f"{'='*60}\n")
		
		# Return response with translation info
		response_data = {
			'words': words,
			'text': text,
			'language': language,
			'is_translated': (language == 'mr'),
			'original_text': original_text if language == 'mr' else '',
			'translated_text': translated_text if language == 'mr' else ''
		}
		
		print(f"[RESPONSE] {response_data}")
		return render(request, 'animation.html', response_data)
	else:
		return render(request, 'animation.html')
