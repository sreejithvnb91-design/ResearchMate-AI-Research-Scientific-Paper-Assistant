
# 🔬 ResearchMate

### AI Research & Scientific Paper Assistant

ResearchMate is an open-source research workspace designed to help
students, researchers, PhD candidates, and academics organize,
analyze, and manage scientific papers.

Upload scientific PDFs, extract their content, generate summaries,
manage research notes, and create basic citations from one
modern dashboard.

![ResearchMate](https://img.shields.io/badge/ResearchMate-v1.0.0-6558df)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

- Upload scientific PDF documents.
- Extract PDF text automatically.
- Generate extractive NLP summaries.
- Organize research papers in a personal library.
- Search paper titles, authors, abstracts and extracted content.
- Save research notes.
- Generate basic APA-style citations.
- Responsive web dashboard.
- Local SQLite database.
- No paid API key required.

## 🖥️ Screenshots

Add your application screenshots here after running the project.

Suggested screenshots:

- Dashboard
- Research paper library
- PDF upload window
- Research summary
- Paper details and notes

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| API Framework | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| PDF Extraction | PyMuPDF |
| Server | Uvicorn |

## 📋 Requirements

- Python 3.10 or newer
- pip
- A modern web browser
- Windows, Linux or macOS

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ResearchMate.git
cd ResearchMate
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
uvicorn app.main:app --reload
```

### 5. Open in your browser

Application:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/api/health

## 📂 Project Structure

```text
ResearchMate/
├── app/
│   ├── __init__.py
│   └── main.py
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── data/
│   └── .gitkeep
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## 📖 How to Use

1. Start the application.
2. Open the dashboard.
3. Select Upload Paper.
4. Choose a scientific PDF.
5. Wait for text extraction.
6. Open the paper from your library.
7. Generate an extractive summary.
8. Add your research notes.
9. Generate and copy a basic citation.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Check API status |
| POST | /api/papers | Upload a PDF |
| GET | /api/papers | List and search papers |
| GET | /api/papers/{id} | Get paper details |
| POST | /api/papers/{id}/summarize | Generate summary |
| PUT | /api/papers/{id}/notes | Save notes |
| GET | /api/papers/{id}/citation | Generate citation |
| DELETE | /api/papers/{id} | Delete a paper |

## 🧠 About the Summarization Engine

ResearchMate v1.0 uses a local extractive NLP summarization
algorithm.

It analyzes sentence-level word frequencies and selects
representative sentences to construct a summary.

It does not currently use a generative large language model.

## 🔐 Privacy

ResearchMate stores extracted paper content and research notes
in a local SQLite database.

The application does not transmit uploaded documents to an
external AI service.

Do not expose the development server publicly without adding
authentication, access control and production security measures.

## 🗺️ Roadmap

- [x] PDF upload
- [x] PDF text extraction
- [x] Research paper library
- [x] Full-text search
- [x] Extractive summarization
- [x] Research notes
- [x] Basic citation generation
- [ ] AI-powered LLM summarization
- [ ] OCR for scanned PDFs
- [ ] DOI and Crossref integration
- [ ] Semantic paper search
- [ ] BibTeX and RIS export
- [ ] Reference management
- [ ] User authentication
- [ ] Docker deployment
- [ ] Collaborative research workspaces

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test your changes.
5. Submit a pull request.

Please open an issue before implementing major changes.

## 📄 License

ResearchMate is released under the MIT License.

See the LICENSE file for details.

## ⭐ Support

If you find ResearchMate useful, please consider giving
the project a star on GitHub.

Built for the research community.
