# Marathi Language Support Added

## Overview
The Text-To-Sign-Language Converter now supports **Marathi (मराठी)** input language in addition to English.

### How it works:
1. **User Input**: User can now select language (English or Marathi) from a dropdown menu
2. **Marathi Translation**: If Marathi text is entered, it is automatically translated to English using Google Translate
3. **Processing**: The English text is then processed using NLP (tokenization, lemmatization, tense detection)
4. **Sign Language Animation**: The processed words are converted to Indian Sign Language animations

## Installation

### Step 1: Update Dependencies
Install the new translation library by running:
```bash
pip install -r requirements.txt
```

The following packages have been added:
- `googletrans==4.0.0` - Free Google Translate API
- `google-cloud-translate==3.11.1` - Alternative for production use

### Step 2: Run the Server
```bash
python manage.py runserver
```

### Step 3: Access the Application
Open your browser and navigate to:
```
http://127.0.0.1:8000/
```

## Usage

### For English Input (Existing Feature)
1. Click "Click to Start" button on home page
2. Select **English** from the Language dropdown (default)
3. Enter or speak your English text
4. Click Submit
5. Watch the sign language animation

### For Marathi Input (New Feature)
1. Click "Click to Start" button on home page
2. Select **Marathi (मराठी)** from the Language dropdown
3. Enter your Marathi text (e.g., "नमस्ते", "मी खुश आहे")
4. Click Submit
5. The system will:
   - Translate Marathi to English automatically
   - Process the English text for NLP
   - Display sign language animations

### Example Marathi Inputs:
- नमस्ते = Hello
- मी खुश आहे = I am happy
- तुम्ही कसे आहात? = How are you?
- आपला नाव काय आहे? = What is your name?

## Technical Implementation

### Changes Made:

#### 1. Updated Requirements (`requirements.txt`)
Added translation libraries for automatic language conversion.

#### 2. Updated Backend (`A2SL/views.py`)
- Added `from googletrans import Translator` import
- Modified `animation_view()` function to:
  - Accept `language` parameter from form
  - Check if input language is Marathi
  - Auto-translate Marathi to English using Google Translate
  - Continue with existing English processing pipeline

```python
# Example code flow:
if language == 'mr':
    translator = Translator()
    translation = translator.translate(text, src_language='mr', dest_language='en')
    text = translation['text']
```

#### 3. Updated Frontend (`templates/animation.html`)
- Added language selection dropdown
- Displays Marathi script name: मराठी
- Added error handling UI for translation failures
- Improved form layout with labels

## Supported Languages

| Language | Code | Display |
|----------|------|---------|
| English | en | English |
| Marathi | mr | Marathi (मराठी) |

### Future Language Support:
To add more languages, update the language dropdown in `animation.html` and the backend will automatically support them through Google Translate:

```html
<option value="hi">Hindi (हिंदी)</option>
<option value="ta">Tamil (தமிழ்)</option>
<option value="te">Telugu (తెలుగు)</option>
<option value="bn">Bengali (বাংলা)</option>
```

## Error Handling

If translation fails:
- An error message will be displayed to the user
- The original Marathi text will be shown
- User can try again or switch to English

## Performance Considerations

- **First Translation**: May take 1-2 seconds on first use (API initialization)
- **Subsequent Translations**: Faster due to caching
- **Internet Required**: Google Translate API requires internet connection

## Troubleshooting

### Issue: "Translation error" message appears
**Solution**: 
- Check internet connection
- Try again after a few seconds
- Verify Marathi text is properly formatted

### Issue: Marathi characters not displaying
**Solution**:
- Ensure your browser supports Unicode
- Most modern browsers (Chrome, Firefox, Edge) support this

### Issue: Animation videos not playing
**Solution**:
- Make sure all MP4 animation files exist in the `/assets` directory
- Check that file permissions are correct

## Testing

Test the feature with these Marathi phrases:
```
नमस्ते (Namaste)
आपल्याला कैसे? (How are you?)
मी विद्यार्थी आहे (I am a student)
कृपया मदत करा (Please help)
```

## Dependencies Version Info

- Django >= 4.1.9
- googletrans == 4.0.0
- NLTK == 3.7
- Python >= 3.7

## Future Enhancements

Possible improvements for future versions:
1. Add voice input support for Marathi
2. Support more Indian languages (Hindi, Tamil, Telugu, etc.)
3. Improve tense detection for Marathi-translated text
4. Cache translations for better performance
5. Add confidence score for translations

## Support

If you encounter any issues:
1. Check the error message displayed
2. Verify your internet connection
3. Clear browser cache and try again
4. Check that all dependencies are installed correctly
