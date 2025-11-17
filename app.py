from flask import Flask, render_template, request, send_file, jsonify
from deep_translator import GoogleTranslator
import os
import re
import time
from werkzeug.utils import secure_filename
from concurrent.futures import ThreadPoolExecutor, as_completed

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def parse_srt(content):
    # Split by double newlines to get individual subtitle blocks
    blocks = re.split(r'\n\n+', content.strip())

    subtitles = []
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            # First line is the index
            index = lines[0].strip()
            # Second line is the timestamp
            if '-->' in lines[1]:
                times = lines[1].strip().split(' --> ')
                if len(times) == 2:
                    start = times[0].strip()
                    end = times[1].strip()
                    # Rest is the text
                    text = '\n'.join(lines[2:]).strip()

                    subtitles.append({
                        'index': index,
                        'start': start,
                        'end': end,
                        'text': text
                    })

    return subtitles

def translate_text(text, target_lang='ckb'):
    try:
        # Map Kurdish Sorani to supported code
        lang_map = {
            'ckb': 'ckb',  # Kurdish Sorani - use ckb directly for Sorani
            'ku': 'ku',    # Kurdish Kurmanji
            'ar': 'ar',
            'tr': 'tr'
        }

        actual_lang = lang_map.get(target_lang, target_lang)

        translator = GoogleTranslator(source='auto', target=actual_lang)
        if len(text) > 4500:
            chunks = [text[i:i+4500] for i in range(0, len(text), 4500)]
            translated_chunks = [translator.translate(chunk) for chunk in chunks]
            return ''.join(translated_chunks)
        result = translator.translate(text)
        return result
    except Exception as e:
        print(f"Translation error for lang {target_lang}: {e}")
        return text

def create_srt(subtitles):
    srt_content = ""
    for sub in subtitles:
        srt_content += f"{sub['index']}\n"
        srt_content += f"{sub['start']} --> {sub['end']}\n"
        srt_content += f"{sub['text']}\n\n"
    return srt_content

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/preview', methods=['POST'])
def preview():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not file.filename.endswith('.srt'):
        return jsonify({'error': 'Only SRT files allowed'}), 400

    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        subtitles = parse_srt(content)

        return jsonify({
            'success': True,
            'filename': filename,
            'subtitles': subtitles,
            'total': len(subtitles)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/translate-single', methods=['POST'])
def translate_single():
    try:
        data = request.get_json()
        text = data.get('text', '')
        target_lang = data.get('target_lang', 'ckb')

        translated_text = translate_text(text, target_lang)

        return jsonify({
            'success': True,
            'translated_text': translated_text
        })
    except Exception as e:
        print(f"Error in translate_single: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/translate-batch-parallel', methods=['POST'])
def translate_batch_parallel():
    try:
        data = request.get_json()
        subtitles = data.get('subtitles', [])
        target_lang = data.get('target_lang', 'ckb')

        def translate_subtitle(sub):
            try:
                translated_text = translate_text(sub['text'], target_lang)
                return {
                    'index': sub['index'],
                    'start': sub['start'],
                    'end': sub['end'],
                    'text': translated_text,
                    'original_index': sub.get('original_index', 0)
                }
            except Exception as e:
                print(f"Translation error for subtitle {sub.get('index')}: {e}")
                return {
                    'index': sub['index'],
                    'start': sub['start'],
                    'end': sub['end'],
                    'text': sub['text'],  # Return original if translation fails
                    'original_index': sub.get('original_index', 0)
                }

        # Use ThreadPoolExecutor with 50 workers for MAXIMUM SPEED
        print(f"Starting parallel translation of {len(subtitles)} subtitles with 50 workers...")
        translated_subs = []
        completed = 0

        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = {executor.submit(translate_subtitle, sub): i for i, sub in enumerate(subtitles)}

            for future in as_completed(futures):
                result = future.result()
                translated_subs.append(result)
                completed += 1
                if completed % 50 == 0:  # Log every 50 completions
                    print(f"Progress: {completed}/{len(subtitles)} translations complete")

        # Sort by original index to maintain order
        translated_subs.sort(key=lambda x: x.get('original_index', 0))
        print(f"All {len(translated_subs)} translations complete!")

        return jsonify({
            'success': True,
            'translated_subtitles': translated_subs
        })

    except Exception as e:
        print(f"Error in translate_batch_parallel: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/translate-batch', methods=['POST'])
def translate_batch():
    try:
        data = request.get_json()
        subtitles = data.get('subtitles', [])
        target_lang = data.get('target_lang', 'ckb')

        translated_subs = []
        for sub in subtitles:
            translated_text = translate_text(sub['text'], target_lang)
            translated_subs.append({
                'index': sub['index'],
                'start': sub['start'],
                'end': sub['end'],
                'text': translated_text
            })

        return jsonify({
            'success': True,
            'translated_subtitles': translated_subs
        })

    except Exception as e:
        print(f"Error in translate_batch: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download-translated', methods=['POST'])
def download_translated():
    try:
        data = request.get_json()
        subtitles = data.get('subtitles', [])
        filename = data.get('filename', 'translated.srt')
        target_lang = data.get('target_lang', 'ckb')

        translated_content = create_srt(subtitles)

        output_filename = f"translated_{target_lang}_{filename}"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(translated_content)

        return jsonify({
            'success': True,
            'filename': output_filename
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    return send_file(filepath, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
