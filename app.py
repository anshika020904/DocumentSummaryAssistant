from flask import Flask, request, jsonify, render_template
import pytesseract
from PIL import Image
import io, os
import pdfplumber
from transformers import pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
import re

app = Flask(__name__)

summarizer = pipeline("summarization")

def extract_text_from_pdf(file_stream):
    text = ""
    try:
        with pdfplumber.open(file_stream) as pdf:
            for p in pdf.pages:
                page_text = p.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print("PDF read error:", e)
    return text

def extract_text_from_image(file_stream):
    try:
        img = Image.open(file_stream).convert("RGB")
        return pytesseract.image_to_string(img)
    except Exception as e:
        print("Image OCR error:", e)
        return ""

def clean_text(t):
    if not t:
        return ""
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def extract_keywords(text, top_n=6):
    if not text or len(text.split()) < 10:
        return []
    try:
        vect = TfidfVectorizer(stop_words='english', max_features=2000, ngram_range=(1,2))
        X = vect.fit_transform([text])
        scores = zip(vect.get_feature_names_out(), X.toarray()[0])
        sorted_feats = sorted(scores, key=lambda x: -x[1])
        keywords = [w for w, s in sorted_feats if s>0][:top_n]
        return keywords
    except Exception as e:
        print("Keyword extraction error:", e)
        return []

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/summarize', methods=['POST'])
def summarize_route():
    if 'document' not in request.files:
        return jsonify({"error":"No file uploaded"}), 400

    file = request.files['document']
    fname = file.filename.lower()

    text = ""
    if fname.endswith('.pdf'):
        file.stream.seek(0)
        text = extract_text_from_pdf(file)
    elif fname.endswith(('.png', '.jpg', '.jpeg')):
        file.stream.seek(0)
        img_bytes = io.BytesIO(file.read())
        img_bytes.seek(0)
        text = extract_text_from_image(img_bytes)
    else:
        return jsonify({"error":"Unsupported file type. Use PDF or image."}), 400

    text = clean_text(text)
    if not text:
        return jsonify({"error":"No readable text found in the document."}), 400

    length = request.form.get('summary_length', 'medium')
   
    max_len = 60 if length=='short' else 150 if length=='medium' else 300
    min_len = 20 if length=='short' else 50 if length=='medium' else 80

    try:
        input_text = text
        if len(input_text) > 4000:
            input_text = input_text[:4000]  

        summary_obj = summarizer(input_text, max_length=max_len, min_length=min_len, do_sample=False)
        summary_text = summary_obj[0]['summary_text'] if summary_obj else ''
    except Exception as e:
        print("Summarization error:", e)
        return jsonify({"error":"Summarization failed."}), 500

    keywords = extract_keywords(text, top_n=6)
    suggestions = []
    if len(text.split()) > 1200:
        suggestions.append("Document is long — consider providing section-wise summaries or shorter sections.")
    if len(keywords) > 0:
        suggestions.append("Focus on: " + ", ".join(keywords[:4]) + ".")
    if not suggestions:
        suggestions = ["Summary looks good. Consider trimming verbose examples for clarity."]

    return jsonify({
        "summary": summary_text,
        "keywords": keywords,
        "suggestions": " ".join(suggestions)
    })

if __name__ == '__main__':
   
    app.run(debug=True)
