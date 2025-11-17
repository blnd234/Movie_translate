# Kurdish SRT Translator - Free & Unlimited

A fast, modern web application to translate SRT subtitle files to Kurdish and other languages automatically.

## Features

- Upload SRT files (up to 50MB)
- Translate to Kurdish (Kurmanji & Sorani)
- Support for multiple languages (Arabic, Turkish, Persian, English)
- 100% Free & Unlimited translations
- Lightning fast processing
- Modern, responsive UI with drag-and-drop
- Automatic download of translated files

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

### 3. Open in Browser

Navigate to: `http://localhost:5000`

## How to Use

1. Open the website in your browser
2. Drag and drop your SRT file or click to browse
3. Select your target language (default: Kurdish Kurmanji)
4. Click "Translate"
5. Wait for processing (shows progress bar)
6. Translated file downloads automatically

## Supported Languages

- Kurdish (Kurmanji) - `ku`
- Kurdish (Sorani) - `ckb`
- Arabic - `ar`
- Turkish - `tr`
- Persian (Farsi) - `fa`
- English - `en`

## Technical Details

- **Backend**: Flask (Python)
- **Translation**: Google Translate via deep-translator
- **Frontend**: Alpine.js for reactivity
- **Design**: Modern gradient UI with smooth animations

## File Structure

```
alpinejs/
├── app.py                          # Flask application
├── requirements.txt                # Python dependencies
├── templates/
│   └── index.html                  # Frontend UI
├── uploads/                        # Uploaded and translated files
└── Spider.Man.2002.Subtitles-en.srt   # Example SRT file
```

## Performance

- Handles large SRT files efficiently
- Automatic chunking for long text
- Rate limiting prevention
- Progress tracking

## Notes

- Uses Google Translate (free, no API key needed)
- Processes subtitles while preserving timing
- Works offline once dependencies are installed
- No data stored permanently (files in uploads folder)
