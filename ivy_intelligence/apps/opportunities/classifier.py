"""
AI-Based Domain Classification Module
======================================
Uses TF-IDF vectorization + Naive Bayes / Logistic Regression to classify
extracted opportunity text into predefined academic domains.

The classifier is trained on a curated seed dataset and improves over time
as more opportunities are stored in the database.

Usage:
    from ivy_intelligence.apps.opportunities.classifier import DomainClassifier
    clf = DomainClassifier()
    domain, confidence = clf.classify("Deep learning research internship at MIT...")
"""

import re
import logging
from typing import Tuple, List

logger = logging.getLogger(__name__)


# ── Seed Training Data ────────────────────────────────────────────────────────
# Each tuple: (text_sample, domain_code)
SEED_TRAINING_DATA = [
    # AI / ML
    ("machine learning research internship deep learning neural networks",            "AI"),
    ("artificial intelligence workshop GPT transformer models",                       "AI"),
    ("reinforcement learning robotics autonomous systems",                            "AI"),
    ("computer vision image recognition object detection",                            "ML"),
    ("natural language processing sentiment analysis NLP",                            "ML"),
    ("data mining predictive modeling classification regression",                     "ML"),
    ("generative AI diffusion models stable diffusion",                               "AI"),
    ("AI safety alignment large language models",                                     "AI"),

    # CS
    ("software engineering internship full stack web development",                    "CS"),
    ("algorithms data structures competitive programming",                            "CS"),
    ("distributed systems cloud computing AWS kubernetes",                            "CS"),
    ("operating systems compilers programming languages",                             "CS"),
    ("software testing quality assurance DevOps CI/CD",                              "CS"),
    ("open source contribution GitHub hackathon coding challenge",                    "CS"),

    # Data Science
    ("data analysis visualization Tableau Power BI Excel",                           "DS"),
    ("statistics statistical modeling hypothesis testing",                            "DS"),
    ("big data Hadoop Spark data engineering pipeline",                               "DS"),
    ("data science fellowship analytics research",                                    "DS"),

    # Biomedical
    ("biomedical research genomics CRISPR gene editing",                              "BIO"),
    ("clinical trials drug discovery pharmacology",                                   "BIO"),
    ("neuroscience brain imaging cognitive science",                                  "BIO"),
    ("biotechnology lab internship molecular biology",                                "BIO"),
    ("public health epidemiology disease prevention",                                 "BIO"),
    ("medical research cancer immunotherapy oncology",                                "BIO"),

    # ECE
    ("electrical engineering circuit design VLSI semiconductor",                      "ECE"),
    ("embedded systems microcontroller Arduino Raspberry Pi",                         "ECE"),
    ("signal processing communications wireless 5G",                                  "ECE"),
    ("power systems renewable energy solar wind",                                     "ECE"),
    ("robotics control systems automation",                                           "ECE"),

    # Mechanical Engineering
    ("mechanical engineering thermodynamics fluid dynamics",                           "ME"),
    ("manufacturing aerospace materials science",                                     "ME"),
    ("CAD CAM finite element analysis structural",                                    "ME"),
    ("automotive engineering engine design",                                          "ME"),

    # Law
    ("law school moot court legal research internship",                               "LAW"),
    ("intellectual property patent trademark copyright",                              "LAW"),
    ("international law human rights policy advocacy",                                "LAW"),
    ("corporate law securities compliance regulation",                                "LAW"),
    ("constitutional law civil rights litigation",                                    "LAW"),

    # Business
    ("finance investment banking equity research",                                    "BUS"),
    ("entrepreneurship startup venture capital",                                      "BUS"),
    ("marketing strategy consulting MBA",                                             "BUS"),
    ("economics microeconomics macroeconomics econometrics",                          "BUS"),
    ("accounting audit financial modeling CFA",                                       "BUS"),

    # Social Sciences
    ("psychology cognitive behavioral therapy research",                              "SOC"),
    ("sociology anthropology qualitative research",                                   "SOC"),
    ("political science international relations",                                     "SOC"),
    ("education pedagogy curriculum development",                                     "SOC"),
    ("history philosophy cultural studies",                                           "SOC"),

    # Physics
    ("quantum mechanics particle physics CERN",                                       "PHY"),
    ("astrophysics cosmology telescope observatory",                                  "PHY"),
    ("condensed matter physics materials",                                            "PHY"),
    ("nuclear physics fusion energy reactor",                                         "PHY"),

    # Mathematics
    ("pure mathematics topology algebra number theory",                               "MATH"),
    ("applied mathematics optimization linear programming",                           "MATH"),
    ("cryptography security mathematical proofs",                                     "MATH"),
    ("actuarial science probability stochastic processes",                            "MATH"),

    # Environmental
    ("environmental science climate change sustainability",                            "ENV"),
    ("ecology conservation biology ecosystem",                                        "ENV"),
    ("geoscience oceanography atmospheric science",                                   "ENV"),
    ("green energy carbon footprint environmental policy",                            "ENV"),

    # Cybersecurity
    ("cybersecurity penetration testing ethical hacking",                             "CYB"),
    ("network security firewall intrusion detection",                                 "CYB"),
    ("cryptography blockchain security audit",                                        "CYB"),
    ("malware analysis digital forensics incident response",                          "CYB"),
]

# Domain code → human-readable label
DOMAIN_LABELS = {
    'AI':   'Artificial Intelligence',
    'ML':   'Machine Learning',
    'CS':   'Computer Science',
    'BIO':  'Biomedical & Healthcare',
    'ECE':  'Electrical & Computer Engineering',
    'ME':   'Mechanical Engineering',
    'LAW':  'Law & Policy',
    'BUS':  'Business & Finance',
    'SOC':  'Social Sciences',
    'PHY':  'Physics',
    'MATH': 'Mathematics & Statistics',
    'ENV':  'Environmental Science',
    'DS':   'Data Science',
    'CYB':  'Cybersecurity',
    'OTH':  'Other',
}


class DomainClassifier:
    """
    Lightweight ML-based classifier for academic opportunity domains.

    Uses TF-IDF vectorization with Logistic Regression.
    Falls back to keyword matching if sklearn is not installed.
    """

    def __init__(self):
        self._model = None
        self._vectorizer = None
        self._trained = False
        self._train()

    def _preprocess(self, text: str) -> str:
        """Clean and normalize text."""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _train(self):
        """Train the classifier on seed data."""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import Pipeline

            texts = [self._preprocess(t) for t, _ in SEED_TRAINING_DATA]
            labels = [label for _, label in SEED_TRAINING_DATA]

            self._pipeline = Pipeline([
                ('tfidf', TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=5000,
                    sublinear_tf=True
                )),
                ('clf', LogisticRegression(
                    C=5.0,
                    max_iter=1000,
                    random_state=42
                ))
            ])
            self._pipeline.fit(texts, labels)
            self._trained = True
            logger.info("DomainClassifier trained successfully on %d samples", len(texts))

        except ImportError:
            logger.warning("sklearn not available. Using keyword-based classification fallback.")
            self._trained = False

    def classify(self, text: str) -> Tuple[str, float]:
        """
        Classify text into a domain.

        Returns:
            (domain_code, confidence_score)
        """
        if not text or not text.strip():
            return 'OTH', 0.0

        clean = self._preprocess(text)

        if self._trained:
            return self._classify_ml(clean)
        else:
            return self._classify_keywords(clean)

    def _classify_ml(self, clean_text: str) -> Tuple[str, float]:
        """Use trained ML model."""
        try:
            proba = self._pipeline.predict_proba([clean_text])[0]
            classes = self._pipeline.classes_
            best_idx = proba.argmax()
            return classes[best_idx], float(proba[best_idx])
        except Exception as e:
            logger.error("ML classification error: %s", e)
            return self._classify_keywords(clean_text)

    def _classify_keywords(self, clean_text: str) -> Tuple[str, float]:
        """
        Fallback keyword-based classification.
        Returns domain with most keyword matches.
        """
        keyword_map = {
            'AI':   ['artificial intelligence', 'deep learning', 'neural network',
                     'gpt', 'llm', 'generative', 'ai safety', 'alignment'],
            'ML':   ['machine learning', 'classification', 'regression', 'nlp',
                     'computer vision', 'random forest', 'gradient boosting'],
            'CS':   ['software', 'programming', 'algorithm', 'web development',
                     'full stack', 'backend', 'frontend', 'devops', 'cloud'],
            'DS':   ['data science', 'data analysis', 'visualization', 'statistics',
                     'big data', 'analytics', 'tableau', 'pandas'],
            'BIO':  ['biomedical', 'biology', 'genomics', 'clinical', 'medical',
                     'pharmacy', 'neuroscience', 'cancer', 'health'],
            'ECE':  ['electrical', 'circuit', 'vlsi', 'signal processing',
                     'embedded', 'wireless', 'semiconductor', 'power'],
            'ME':   ['mechanical', 'thermodynamics', 'fluid', 'aerospace',
                     'manufacturing', 'cad', 'automotive'],
            'LAW':  ['law', 'legal', 'court', 'patent', 'intellectual property',
                     'regulation', 'compliance', 'litigation'],
            'BUS':  ['finance', 'investment', 'startup', 'economics', 'accounting',
                     'marketing', 'consulting', 'venture capital', 'mba'],
            'SOC':  ['psychology', 'sociology', 'political science', 'education',
                     'history', 'culture', 'qualitative'],
            'PHY':  ['physics', 'quantum', 'particle', 'astrophysics', 'nuclear'],
            'MATH': ['mathematics', 'topology', 'algebra', 'cryptography',
                     'probability', 'optimization', 'actuarial'],
            'ENV':  ['environment', 'climate', 'sustainability', 'ecology',
                     'conservation', 'renewable', 'carbon'],
            'CYB':  ['cybersecurity', 'hacking', 'penetration', 'network security',
                     'forensics', 'malware', 'firewall'],
        }

        scores = {}
        for domain, keywords in keyword_map.items():
            score = sum(1 for kw in keywords if kw in clean_text)
            if score > 0:
                scores[domain] = score

        if not scores:
            return 'OTH', 0.0

        best_domain = max(scores, key=scores.get)
        total = sum(scores.values())
        confidence = scores[best_domain] / total
        return best_domain, round(confidence, 3)

    def get_label(self, domain_code: str) -> str:
        """Convert domain code to human-readable label."""
        return DOMAIN_LABELS.get(domain_code, 'Other')

    def retrain_from_db(self):
        """
        Re-train classifier using opportunities already in the DB
        (called periodically to improve accuracy over time).
        """
        try:
            from ivy_intelligence.apps.opportunities.models import Opportunity
            qs = Opportunity.objects.exclude(domain='OTH').values_list('description', 'title', 'domain')

            if qs.count() < 20:
                logger.info("Not enough DB data to retrain. Using seed data only.")
                return

            texts = [self._preprocess(f"{title} {desc}") for desc, title, _ in qs]
            labels = [domain for _, _, domain in qs]

            # Combine with seed data
            seed_texts = [self._preprocess(t) for t, _ in SEED_TRAINING_DATA]
            seed_labels = [l for _, l in SEED_TRAINING_DATA]
            all_texts = seed_texts + texts
            all_labels = seed_labels + labels

            self._pipeline.fit(all_texts, all_labels)
            logger.info("DomainClassifier retrained on %d total samples", len(all_texts))

        except Exception as e:
            logger.error("Failed to retrain classifier: %s", e)


# Module-level singleton
_classifier_instance = None


def get_classifier() -> DomainClassifier:
    """Get or create the global classifier instance."""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = DomainClassifier()
    return _classifier_instance
