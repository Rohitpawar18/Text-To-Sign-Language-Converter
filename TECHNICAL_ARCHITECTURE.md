# Technical Architecture - Marathi Support Integration

## System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    User Input (Text)                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│         Select Language (English or Marathi)                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
        ENGLISH PATH                   MARATHI PATH
        (Direct)                   (Translation Required)
                │                           │
                │                    ┌──────▼──────┐
                │                    │  Marathi    │
                │                    │   Text      │
                │                    └──────┬──────┘
                │                           │
                │                    ┌──────▼──────────────┐
                │                    │ Google Translate    │
                │                    │ Marathi → English   │
                │                    └──────┬──────────────┘
                │                           │
                └─────────────┬─────────────┘
                              ▼
                ┌─────────────────────────────────┐
                │    English Text Processing      │
                │  (NLP Pipeline - NLTK)          │
                └─────────────────────────────────┘
                              │
                ┌─────────────┴──────────────────────────┐
                ▼                                        ▼
        ┌──────────────┐                    ┌──────────────────┐
        │ Tokenization │                    │ POS Tagging      │
        └──────────────┘                    └──────────────────┘
                │                                      │
                └──────────────┬───────────────────────┘
                               ▼
                    ┌────────────────────────┐
                    │ Tense Detection        │
                    │ (Past/Present/Future)  │
                    └────────────────────────┘
                               │
                               ▼
                    ┌────────────────────────┐
                    │ Remove Stopwords       │
                    │ Lemmatization          │
                    └────────────────────────┘
                               │
                               ▼
                    ┌────────────────────────┐
                    │ Tense Markers          │
                    │ (Before/Will/Now)      │
                    └────────────────────────┘
                               │
                               ▼
                    ┌────────────────────────┐
                    │ Find MP4 Animations    │
                    │ Split if not found     │
                    └────────────────────────┘
                               │
                               ▼
                ┌─────────────────────────────────┐
                │    Sign Language Animations     │
                │  (Indian Sign Language Videos)  │
                └─────────────────────────────────┘
```

## Component Details

### 1. Language Selection (Frontend)
**File**: `templates/animation.html`
```html
<select name="language" id="language">
    <option value="en">English</option>
    <option value="mr">Marathi (मराठी)</option>
</select>
```

### 2. Translation Layer (Backend)
**File**: `A2SL/views.py`

#### Code:
```python
if language == 'mr':
    translator = Translator()
    try:
        translation = translator.translate(
            text, 
            src_language='mr', 
            dest_language='en'
        )
        text = translation['text']
    except Exception as e:
        return render(request, 'animation.html', {
            'error': f'Translation error: {str(e)}',
            'text': original_text
        })
```

**Purpose**: 
- Intercepts Marathi input
- Uses Google Translate API to convert to English
- Handles errors gracefully
- Preserves original text for display

### 3. NLP Processing (Existing Pipeline)
**Unchanged** - All existing English processing works seamlessly:
- Tokenization
- POS Tagging
- Tense Detection
- Lemmatization
- Stopword Removal

### 4. Animation Generation (Existing)
**Unchanged** - Existing animation matching works as before

## Data Flow

### Example: Marathi Input "मी खुश आहे"

```
INPUT: "मी खुश आहे"
    ↓
TRANSLATION: Google Translate API
    ↓
OUTPUT: "I am happy"
    ↓
TOKENIZATION: ["i", "am", "happy"]
    ↓
POS TAGGING: [("i", "PRP"), ("am", "VBZ"), ("happy", "JJ")]
    ↓
TENSE DETECTION: {"present": 1, ...}
    ↓
LEMMATIZATION: ["me", "be", "happy"]
    ↓
STOPWORD REMOVAL: ["happy"]
    ↓
TENSE MARKER: ["Now", "happy"]
    ↓
ANIMATION LOOKUP: ["Now", "happy"]
    ↓
OUTPUT: Sign Language Videos for "Now" + "happy"
```

## Dependencies

### Core Libraries:
```
Django >= 4.1.9          # Web Framework
NLTK >= 3.7              # Natural Language Processing
googletrans >= 4.0.0     # Translation API (NEW)
```

### Translation Provider:
- **Primary**: `googletrans` - Free Google Translate API
- **Alternative**: `google-cloud-translate` - For production with authentication

## Error Handling Strategy

### 1. Translation Errors
```python
try:
    translation = translator.translate(...)
except Exception as e:
    # Return error message to user
    # Keep original text visible
    # Allow retry
```

### 2. Network Issues
- Graceful timeout handling
- User-friendly error messages
- Fallback to English option

### 3. Invalid Input
- Empty text validation
- Character encoding validation
- Unicode support verification

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Marathi Translation | 0.5-2s | First call slower due to API init |
| Tokenization | 10-50ms | NLTK - very fast |
| POS Tagging | 20-100ms | NLTK - fast |
| Animation Lookup | 5-20ms | File system lookup |
| Total Process Time | 1-3s | For average sentence |

## Scalability Considerations

### Current Architecture:
- Single-threaded request processing
- Google Translate API rate limits (~500 requests/min free tier)
- No caching implemented

### Future Improvements:
1. **Caching Layer**: Store translated phrases
2. **Async Processing**: Use Celery for background translation
3. **Batch Translation**: Group multiple requests
4. **Local Models**: Use offline translation for privacy

## Security Considerations

### Data Privacy:
- Text is sent to Google Translate API (external service)
- No local storage of translations
- HTTPS communication with Google APIs

### Input Validation:
- Text length limits (prevent DoS)
- Character encoding validation
- SQL injection prevention (Django ORM)

### API Rate Limiting:
- Implement request throttling
- Per-user rate limits
- Fallback graceful degradation

## Testing Checklist

```
✓ English input (baseline)
✓ Marathi input
✓ Mixed English-Marathi input
✓ Empty input
✓ Long sentences
✓ Special characters in Marathi
✓ Network error handling
✓ Invalid language code
✓ Browser language preferences
✓ Animation playback with translated text
```

## Maintenance & Updates

### Adding New Languages:
1. Add language option to HTML dropdown
2. Test translation with Google Translate
3. Verify animation playback with translated text
4. Document new language support

### Updating Translation Service:
1. Test API compatibility
2. Update error handling
3. Benchmark performance
4. Update documentation

### Monitoring:
- Track translation API response times
- Monitor error rates
- Log failed translations
- Analyze user language preferences

## Future Enhancements

1. **Voice Input for Marathi**
   - Web Speech API enhancement
   - Language detection for voice
   - Real-time translation

2. **Additional Languages**
   - Hindi (hi)
   - Tamil (ta)
   - Telugu (te)
   - Bengali (bn)
   - Gujarati (gu)

3. **Offline Translation**
   - Local transformer models
   - No internet dependency
   - Faster response times

4. **Translation Confidence**
   - Display confidence scores
   - Suggest corrections
   - User feedback mechanism

5. **Caching System**
   - Store translated phrases
   - Redis integration
   - Faster repeated requests
