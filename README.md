# 🚀 SkillPath — Full Stack

AI-powered career roadmap generator · **FastAPI + MySQL + Gemini AI**

---

## 📁 Structure

```
SKILLPATH/
├── backend/
│   ├── routes/
│   │   ├── __init__.py
│   │   └── roadmap.py       ← All /api/roadmaps/* endpoints
│   ├── database.py          ← MySQL connection pool
│   ├── main.py              ← FastAPI app entry point
│   ├── models.py            ← Pydantic request/response models
│   └── requirements.txt
├── database/
│   └── schema.sql           ← MySQL schema
├── frontend/
│   ├── css/style.css
│   ├── js/main.js
│   └── index.html
├── .env                     ← Secrets (never commit!)
└── .gitignore
```

---

## ⚙️ Setup

### 1. Virtual environment & install
```bash
cd SKILLPATH
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
```

### 2. Configure `.env`
```
DB_HOST=localhost
DB_PORT=3306
DB_NAME=skillpath_db
DB_USER=root
DB_PASSWORD=your_password

GEMINI_API_KEY=your_gemini_key   # https://aistudio.google.com/app/apikey

CORS_ORIGINS=http://127.0.0.1:5500,http://localhost:5500
```

### 3. Create MySQL database
```bash
mysql -u root -p < database/schema.sql
```

### 4. Run the API
```bash
uvicorn backend.main:app --reload --port 8000
```
Swagger docs → http://localhost:8000/docs

### 5. Open frontend
Open `frontend/index.html` with **Live Server** on port 5500.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API status |
| `GET` | `/docs` | Swagger UI |
| `POST` | `/api/roadmaps/generate` | Generate + save roadmap |
| `GET` | `/api/roadmaps/` | List all roadmaps |
| `GET` | `/api/roadmaps/{slug}` | Get roadmap by slug |
| `DELETE` | `/api/roadmaps/{slug}` | Delete roadmap |
| `GET` | `/api/roadmaps/health/check` | DB health check |

### POST `/api/roadmaps/generate`
```json
{
  "goal": "Full Stack Developer",
  "current_role": "CS Student",
  "current_skills": "HTML, CSS, basic JS",
  "timeframe": "6 months",
  "focus_area": "React, Node.js, getting first job"
}
```
