# Quick Setup Guide - Marathi Support

## Step 1: Install Updated Dependencies
```bash
pip install -r requirements.txt
```

## Step 2: Run the Server
```bash
python manage.py runserver
```

## Step 3: Access the Application
Open your browser and go to:
```
http://127.0.0.1:8000/
```

## How to Use Marathi Feature

1. Click **"Click to Start"** button
2. Select **"Marathi (मराठी)"** from the Language dropdown
3. Enter Marathi text (e.g., नमस्ते, मी खुश आहे)
4. Click **Submit**
5. The system will automatically translate to English and show sign language animations

## Example Marathi Phrases to Test

| Marathi | English | 
|---------|---------|
| नमस्ते | Hello |
| मी खुश आहे | I am happy |
| आपला नाव काय आहे? | What is your name? |
| धन्यवाद | Thank you |
| कृपया मदत करा | Please help |

## What Changed

✅ **requirements.txt** - Added `googletrans` library for translation
✅ **A2SL/views.py** - Added Marathi to English translation logic
✅ **templates/animation.html** - Added language selector dropdown

## Features

- ✅ English input (existing feature)
- ✅ Marathi input (new feature)
- ✅ Automatic translation from Marathi to English
- ✅ Full sign language animation support for translated text
- ✅ Error handling for translation failures

## Note

- Internet connection is required (uses Google Translate API)
- Translation is fast for most texts
- All sign language animations work with translated Marathi text
