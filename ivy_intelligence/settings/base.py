"""
Base Django settings for Ivy League Opportunity Intelligence System.
"""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = os.environ.get(
    'SECRET_KEY',
    'django-insecure-ivy-league-change-in-production-xyz123'
)

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'ivy_intelligence.apps.opportunities',
    'ivy_intelligence.apps.students',
    'ivy_intelligence.apps.community',
    'ivy_intelligence.apps.incoscore',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ivy_intelligence.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'ivy_intelligence' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ivy_intelligence.wsgi.application'
ASGI_APPLICATION = 'ivy_intelligence.asgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'ivy_intelligence' / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = '/students/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

CORS_ALLOW_ALL_ORIGINS = True

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

# ── Ivy League Sources for Scraper ────────────────────────────────────────────
IVY_LEAGUE_SOURCES = [
    {
        'university': 'Harvard University',
        'base_url': 'https://www.harvard.edu',
        'opportunities_url': 'https://college.harvard.edu/opportunities',
        'rss': 'https://news.harvard.edu/gazette/feed/',
    },
    {
        'university': 'MIT',
        'base_url': 'https://web.mit.edu',
        'opportunities_url': 'https://urop.mit.edu/opportunities',
        'rss': 'https://news.mit.edu/rss/research',
    },
    {
        'university': 'Stanford University',
        'base_url': 'https://www.stanford.edu',
        'opportunities_url': 'https://undergradresearch.stanford.edu/find-opportunities',
        'rss': 'https://news.stanford.edu/feed/',
    },
    {
        'university': 'Yale University',
        'base_url': 'https://www.yale.edu',
        'opportunities_url': 'https://science.yalecollege.yale.edu/research-opportunities',
        'rss': 'https://news.yale.edu/feeds/news',
    },
    {
        'university': 'Princeton University',
        'base_url': 'https://www.princeton.edu',
        'opportunities_url': 'https://research.princeton.edu/undergraduate-research',
        'rss': 'https://www.princeton.edu/feed/',
    },
    {
        'university': 'Columbia University',
        'base_url': 'https://www.columbia.edu',
        'opportunities_url': 'https://www.cc-seas.columbia.edu/opportunities',
        'rss': 'https://news.columbia.edu/feed',
    },
    {
        'university': 'University of Pennsylvania',
        'base_url': 'https://www.upenn.edu',
        'opportunities_url': 'https://www.vpul.upenn.edu/opportunities',
        'rss': 'https://penntoday.upenn.edu/feed',
    },
    {
        'university': 'Dartmouth College',
        'base_url': 'https://home.dartmouth.edu',
        'opportunities_url': 'https://www.dartmouth.edu/ugar',
        'rss': 'https://home.dartmouth.edu/news/feed',
    },
    {
        'university': 'Brown University',
        'base_url': 'https://www.brown.edu',
        'opportunities_url': 'https://college.brown.edu/academics/research',
        'rss': 'https://www.brown.edu/news/rss',
    },
    {
        'university': 'Cornell University',
        'base_url': 'https://www.cornell.edu',
        'opportunities_url': 'https://www.engineering.cornell.edu/research/undergraduate-research',
        'rss': 'https://news.cornell.edu/feeds/news',
    },
]

# Scraper runs every X seconds
SCRAPER_INTERVAL_SECONDS = 3600

# ── InCoScore Algorithm Weights ───────────────────────────────────────────────
INCOSCORE_WEIGHTS = {
    'hackathon_win': 15,
    'hackathon_participate': 5,
    'internship': 20,
    'research_paper_published': 30,
    'research_paper_under_review': 15,
    'competition_win': 15,
    'competition_participate': 5,
    'coding_score_per_100': 10,
    'community_posts': 1,
    'community_likes_received': 0.5,
    'scholarship_received': 20,
    'workshop_attended': 3,
    'conference_presented': 10,
    'conference_attended': 3,
}

# ── Domain Labels for AI Classifier ──────────────────────────────────────────
OPPORTUNITY_DOMAINS = [
    'Artificial Intelligence',
    'Machine Learning',
    'Computer Science',
    'Biomedical & Healthcare',
    'Electrical & Computer Engineering',
    'Mechanical Engineering',
    'Law & Policy',
    'Business & Finance',
    'Social Sciences',
    'Physics',
    'Mathematics & Statistics',
    'Environmental Science',
    'Data Science',
    'Cybersecurity',
    'Other',
]

OPPORTUNITY_TYPES = [
    'Research Internship',
    'Scholarship',
    'Workshop',
    'Hackathon',
    'Conference',
    'Fellowship',
    'Competition',
    'Seminar',
    'Exchange Program',
    'Grant',
    'Other',
]
