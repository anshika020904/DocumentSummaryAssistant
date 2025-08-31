# Document Summary Assistant

**Short approach (200 words)**  
This application accepts PDF and image documents, extracts text using reliable open-source tools, and produces concise, configurable summaries. For scanned images we use Tesseract OCR (pytesseract), and for PDFs we use `pdfplumber` to maintain layout-aware text extraction. Summarization leverages a transformer-based model through Hugging Face `transformers` pipeline to produce short, medium, or long summaries. To surface main ideas, a TF-IDF extractor (scikit-learn) identifies top keywords, which helps highlight themes and form brief improvement suggestions. The app's frontend provides a drag-and-drop or click-to-upload area, a summary-length selector, and responsive, easy-to-read results. Loading states and friendly error messages ensure a good user experience. The backend is a Flask server; each request handles file processing, text cleaning, summarization, keyword extraction, and returns a structured JSON payload. This approach mixes robust open-source tooling with simple web UI patterns to deliver a practical, production-minded prototype suitable for evaluation in hiring assessments.

## Run locally (Windows 11)
1. Ensure Python 3.x installed and Tesseract OCR installed. If Tesseract is not in PATH, edit `app.py` and set `pytesseract.pytesseract.tesseract_cmd`.
2. From project folder: `python -m pip install -r requirements.txt`
3. Run: `python app.py`
4. Open browser: `http://127.0.0.1:5000/`

## Deliverables
- App URL (deploy to Heroku/Vercel)
- GitHub repo: include all files above
- README with 200-word approach (this file)
