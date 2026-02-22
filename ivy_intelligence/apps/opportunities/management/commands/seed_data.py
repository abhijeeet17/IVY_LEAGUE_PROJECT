from django.core.management.base import BaseCommand
from datetime import date, timedelta
import random
import hashlib


SAMPLE_OPPORTUNITIES = [

    # MIT
    {
        "title": "MIT Summer Research Program in Machine Learning",
        "description": "8-week research program in deep learning and AI safety.",
        "university_name": "MIT",
        "domain": "AI",
        "opportunity_type": "RESEARCH",
        "deadline": date.today() + timedelta(days=45),
        "stipend": "$6,000",
        "location": "Cambridge, MA",
        "required_skills": "Python, PyTorch",
        "status": "OPEN",
    },
    {
        "title": "MIT Quantum Computing Workshop",
        "description": "Hands-on workshop on quantum computing fundamentals.",
        "university_name": "MIT",
        "domain": "PHY",
        "opportunity_type": "WORKSHOP",
        "deadline": date.today() + timedelta(days=25),
        "stipend": "Scholarship available",
        "location": "Cambridge, MA",
        "required_skills": "Linear Algebra, Python",
        "status": "OPEN",
    },

    # Harvard
    {
        "title": "Harvard Environmental Science Scholarship",
        "description": "Scholarship for sustainability research.",
        "university_name": "Harvard University",
        "domain": "ENV",
        "opportunity_type": "SCHOLARSHIP",
        "deadline": date.today() + timedelta(days=50),
        "stipend": "$15,000",
        "location": "Cambridge, MA",
        "required_skills": "Environmental Science",
        "status": "OPEN",
    },

    # Yale
    {
        "title": "Yale Data Science Fellowship",
        "description": "12-month fellowship applying data science to global challenges.",
        "university_name": "Yale University",
        "domain": "DS",
        "opportunity_type": "FELLOWSHIP",
        "deadline": date.today() + timedelta(days=40),
        "stipend": "$20,000",
        "location": "New Haven, CT",
        "required_skills": "Python, R, SQL",
        "status": "OPEN",
    },

    # Princeton
    {
        "title": "Princeton Mathematics Research Internship",
        "description": "Summer research in pure and applied mathematics.",
        "university_name": "Princeton University",
        "domain": "MATH",
        "opportunity_type": "RESEARCH",
        "deadline": date.today() + timedelta(days=35),
        "stipend": "$5,000",
        "location": "Princeton, NJ",
        "required_skills": "Advanced Mathematics",
        "status": "OPEN",
    },

    # Columbia
    {
        "title": "Columbia Entrepreneurship Competition",
        "description": "Startup pitch competition with $100,000 funding prize.",
        "university_name": "Columbia University",
        "domain": "BUS",
        "opportunity_type": "COMPETITION",
        "deadline": date.today() + timedelta(days=30),
        "stipend": "$100,000 prize",
        "location": "New York, NY",
        "required_skills": "Business Strategy, Pitching",
        "status": "OPEN",
    },

    # UPenn
    {
        "title": "UPenn Cybersecurity Research Internship",
        "description": "Research internship in adversarial ML and secure systems.",
        "university_name": "University of Pennsylvania",
        "domain": "CYB",
        "opportunity_type": "RESEARCH",
        "deadline": date.today() + timedelta(days=28),
        "stipend": "$5,500",
        "location": "Philadelphia, PA",
        "required_skills": "C++, Python",
        "status": "OPEN",
    },

    # Brown
    {
        "title": "Brown Neuroscience Summer Scholars Program",
        "description": "Summer research program in neuroscience.",
        "university_name": "Brown University",
        "domain": "BIO",
        "opportunity_type": "RESEARCH",
        "deadline": date.today() + timedelta(days=32),
        "stipend": "$4,500",
        "location": "Providence, RI",
        "required_skills": "Biology, Data Analysis",
        "status": "OPEN",
    },

    # Dartmouth
    {
        "title": "Dartmouth Sustainability Grant",
        "description": "Grant for student-led environmental initiatives.",
        "university_name": "Dartmouth College",
        "domain": "ENV",
        "opportunity_type": "GRANT",
        "deadline": date.today() + timedelta(days=26),
        "stipend": "$3,000",
        "location": "Hanover, NH",
        "required_skills": "Environmental Studies",
        "status": "OPEN",
    },

    # Cornell
    {
        "title": "Cornell Robotics Research Program",
        "description": "Hands-on robotics research opportunity.",
        "university_name": "Cornell University",
        "domain": "ECE",
        "opportunity_type": "RESEARCH",
        "deadline": date.today() + timedelta(days=38),
        "stipend": "$5,500",
        "location": "Ithaca, NY",
        "required_skills": "Robotics, C++",
        "status": "OPEN",
    },

    # Stanford
    {
        "title": "Stanford AI Hackathon",
        "description": "48-hour AI hackathon focused on social impact.",
        "university_name": "Stanford University",
        "domain": "AI",
        "opportunity_type": "HACKATHON",
        "deadline": date.today() + timedelta(days=20),
        "stipend": "Travel grant",
        "location": "Stanford, CA",
        "required_skills": "Python, ML",
        "status": "CLOSING_SOON",
    },
]


UNIVERSITY_URLS = {
    "MIT": ("https://www.mit.edu", "https://summer.mit.edu", "https://summer.mit.edu/apply"),
    "Harvard University": ("https://www.harvard.edu", "https://research.harvard.edu", "https://college.harvard.edu/admissions/apply"),
    "Yale University": ("https://www.yale.edu", "https://news.yale.edu", "https://admissions.yale.edu/apply"),
    "Princeton University": ("https://www.princeton.edu", "https://research.princeton.edu", "https://admission.princeton.edu/apply"),
    "Columbia University": ("https://www.columbia.edu", "https://news.columbia.edu", "https://undergrad.admissions.columbia.edu/apply"),
    "University of Pennsylvania": ("https://www.upenn.edu", "https://penntoday.upenn.edu", "https://admissions.upenn.edu/apply"),
    "Brown University": ("https://www.brown.edu", "https://news.brown.edu", "https://admission.brown.edu/apply"),
    "Dartmouth College": ("https://home.dartmouth.edu", "https://home.dartmouth.edu/news", "https://admissions.dartmouth.edu/apply"),
    "Cornell University": ("https://www.cornell.edu", "https://news.cornell.edu", "https://admissions.cornell.edu/apply"),
    "Stanford University": ("https://www.stanford.edu", "https://news.stanford.edu", "https://admission.stanford.edu/apply"),
}


class Command(BaseCommand):
    help = "Seed database with full Ivy coverage"

    def handle(self, *args, **kwargs):
        from ivy_intelligence.apps.opportunities.models import Opportunity, University
        from django.contrib.auth.models import User
        from ivy_intelligence.apps.students.models import StudentProfile

        Opportunity.objects.all().delete()

        created_count = 0

        for item in SAMPLE_OPPORTUNITIES:
            data = item.copy()
            uni_name = data.pop("university_name")

            website, source, apply = UNIVERSITY_URLS.get(uni_name, ("", "", ""))

            university, _ = University.objects.get_or_create(
                name=uni_name,
                defaults={"website": website}
            )

            content_hash = hashlib.sha256(
                f"{data['title'].lower()}|sample".encode()
            ).hexdigest()

            Opportunity.objects.create(
                content_hash=content_hash,
                university=university,
                university_name=uni_name,
                source_url=source,
                application_url=apply,
                domain_confidence=round(random.uniform(0.8, 0.98), 2),
                **data
            )

            created_count += 1

        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@ivy.edu", "admin123")

        if not User.objects.filter(username="demo_student").exists():
            user = User.objects.create_user("demo_student", "student@ivy.edu", "demo1234")
            StudentProfile.objects.create(user=user, full_name="Demo Student")

        self.stdout.write(self.style.SUCCESS(f"Created {created_count} opportunities"))
        self.stdout.write(self.style.SUCCESS("Database seeded successfully"))