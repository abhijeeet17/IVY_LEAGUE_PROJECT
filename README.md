# 🎓 Ivy League Opportunity Intelligence System

A real-time, AI-powered platform that monitors Ivy League university websites, extracts opportunities (research internships, scholarships, hackathons, workshops, conferences), classifies them by academic domain, and enables students to discover, apply, and network — all in one place.

---

## 🌟 Features

| Module | Description |
|--------|-------------|
| **Real-Time Scraper** | Monitors 10 Ivy League university websites hourly using APScheduler + BeautifulSoup |
| **AI Domain Classifier** | TF-IDF + Logistic Regression classifies opportunities into 14 domains |
| **Student Profiles** | Full academic profile with skills, interests, resume, and achievements |
| **Auto-Application** | Cover letter submission tracked in dashboard |
| **Academic Community** | Posts, comments, likes — a LinkedIn-style feed for students |
| **InCoScore Engine** | Intelligent Competency Score ranking algorithm |
| **REST API** | JSON endpoints for mobile/hybrid app integration |

---

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone https://github.com/YOUR_USERNAME/ivy-intelligence.git
cd ivy-intelligence

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Seed Sample Data

```bash
python manage.py seed_data
```

This creates:
- **10 sample Ivy League opportunities** across AI, Law, Data Science, etc.
- **Admin account**: `admin` / `admin123`
- **Demo student**: `demo_student` / `demo1234` (with achievements & InCoScore)

### 4. Start the Server

```bash
python manage.py runserver
```

Visit: [http://localhost:8000](http://localhost:8000)

---

## 🔁 Real-Time Scraping

The scraper runs automatically every hour via APScheduler.

**To trigger manually:**
- Go to `/opportunities/scraper/status/` (staff only)
- Click "⚡ Trigger Manual Scrape"

**Or via terminal:**
```bash
python manage.py shell -c "from ivy_intelligence.apps.opportunities.scraper import run_scraper; run_scraper()"
```

**Monitored Universities:**
- Harvard, MIT, Stanford, Yale, Princeton
- Columbia, UPenn, Dartmouth, Brown, Cornell

---

## 🧠 AI Domain Classification

Uses `scikit-learn` TF-IDF vectorization + Logistic Regression trained on curated seed data.

```python
from ivy_intelligence.apps.opportunities.classifier import get_classifier
clf = get_classifier()
domain, confidence = clf.classify("Deep learning research internship at MIT")
# Returns: ('AI', 0.92)
```

Supports 14 domains: AI, ML, CS, Data Science, Biomedical, ECE, Law, Business, Social Sciences, Physics, Mathematics, Environmental Science, Cybersecurity.

---

## 📊 InCoScore Algorithm

```
InCoScore = Σ (achievement_weight × achievement_count)

Weights:
  Research Paper Published  → 30 pts
  Internship Completed      → 20 pts
  Scholarship Received      → 20 pts
  Hackathon Win             → 15 pts
  Competition Win           → 15 pts
  Conference Presentation   → 10 pts
  Hackathon Participation   →  5 pts
  Workshop Attended         →  3 pts
  Community Posts           →  1 pt each
```

---

## 📱 REST API Endpoints

```
GET  /api/opportunities/          → List opportunities (with filters)
GET  /api/students/{username}/    → Student profile JSON
```

Query parameters: `domain`, `type`, `limit`, `offset`

Example:
```
GET /api/opportunities/?domain=AI&type=RESEARCH&limit=10
```

---

## 🗂 Project Structure

```
ivy_intelligence/
├── apps/
│   ├── opportunities/       # Core scraper, classifier, models
│   │   ├── scraper.py       # Real-time extraction engine
│   │   ├── classifier.py    # AI domain classification
│   │   ├── scheduler.py     # APScheduler background jobs
│   │   └── models.py        # Opportunity, ScraperLog, Application
│   ├── students/            # Student profiles, achievements
│   ├── community/           # Posts, comments, likes
│   └── incoscore/           # InCoScore ranking engine
├── templates/               # Django HTML templates
├── static/                  # CSS, JS, Images
└── settings/
    └── base.py              # All configuration
```

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | **Django 4.2** (Python) |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Scraping | `requests` + `BeautifulSoup4` |
| AI/ML | `scikit-learn` (TF-IDF + Logistic Regression) |
| Scheduling | `APScheduler` |
| API | Django REST Framework |
| Frontend | HTML + CSS (Responsive, mobile-friendly) |


---

## 📄 License

MIT License — built for academic purposes.
#
