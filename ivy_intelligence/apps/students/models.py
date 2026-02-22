"""
Student Profile & Personalization Module
==========================================
Stores student academic background, skills, interests, resume,
and preferences used to personalize the opportunity feed.
"""

from django.db import models
from django.contrib.auth.models import User
from django.conf import settings


class StudentProfile(models.Model):
    """Extended profile for each registered student."""

    YEAR_CHOICES = [
        ('1', 'First Year'),
        ('2', 'Second Year'),
        ('3', 'Third Year'),
        ('4', 'Fourth Year'),
        ('PG', 'Postgraduate'),
        ('PHD', 'PhD'),
        ('OTHER', 'Other'),
    ]

    DEGREE_CHOICES = [
        ('BTech', 'B.Tech / B.E.'),
        ('BSc', 'B.Sc.'),
        ('BCA', 'BCA'),
        ('BCom', 'B.Com'),
        ('BA', 'B.A.'),
        ('MTech', 'M.Tech'),
        ('MSc', 'M.Sc.'),
        ('MBA', 'MBA'),
        ('MCA', 'MCA'),
        ('PhD', 'Ph.D.'),
        ('Other', 'Other'),
    ]

    # Link to Django auth user
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')

    # Personal info
    full_name = models.CharField(max_length=200)
    bio = models.TextField(blank=True, max_length=1000)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=200, blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)

    # Academic info
    university_name = models.CharField(max_length=300, blank=True)
    degree = models.CharField(max_length=20, choices=DEGREE_CHOICES, blank=True)
    major = models.CharField(max_length=200, blank=True)
    year_of_study = models.CharField(max_length=10, choices=YEAR_CHOICES, blank=True)
    cgpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    graduation_year = models.PositiveIntegerField(null=True, blank=True)

    # Skills & interests (comma-separated for simplicity; tags library optional)
    skills = models.TextField(
        blank=True,
        help_text='Comma-separated: Python, Machine Learning, React'
    )
    interests = models.TextField(
        blank=True,
        help_text='Domain codes comma-separated: AI,CS,DS'
    )
    preferred_opportunity_types = models.TextField(
        blank=True,
        help_text='Type codes comma-separated: RESEARCH,SCHOLARSHIP'
    )

    # Resume
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    resume_text = models.TextField(blank=True, help_text='Parsed resume text for auto-fill')

    # Settings
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['full_name']

    def __str__(self):
        return f"{self.full_name} (@{self.user.username})"

    @property
    def skills_list(self):
        return [s.strip() for s in self.skills.split(',') if s.strip()]

    @property
    def interests_list(self):
        return [i.strip() for i in self.interests.split(',') if i.strip()]

    @property
    def initials(self):
        parts = self.full_name.split()
        return ''.join(p[0].upper() for p in parts[:2])


class AcademicAchievement(models.Model):
    """
    Individual academic achievements that feed into InCoScore.
    Students add these manually and they are verified by admins if needed.
    """

    ACHIEVEMENT_TYPE_CHOICES = [
        ('HACKATHON_WIN', 'Hackathon — Winner'),
        ('HACKATHON_PART', 'Hackathon — Participant'),
        ('INTERNSHIP', 'Internship Completed'),
        ('RESEARCH_PUB', 'Research Paper Published'),
        ('RESEARCH_REV', 'Research Paper Under Review'),
        ('COMP_WIN', 'Competition — Winner'),
        ('COMP_PART', 'Competition — Participant'),
        ('SCHOLARSHIP', 'Scholarship Received'),
        ('WORKSHOP', 'Workshop Attended'),
        ('CONFERENCE_PRES', 'Conference — Presented Paper'),
        ('CONFERENCE_ATT', 'Conference — Attended'),
        ('CODING_SCORE', 'Competitive Coding Score'),
        ('OTHER', 'Other'),
    ]

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='achievements'
    )
    achievement_type = models.CharField(max_length=30, choices=ACHIEVEMENT_TYPE_CHOICES)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    organization = models.CharField(max_length=200, blank=True)
    date = models.DateField(null=True, blank=True)
    proof_url = models.URLField(blank=True)
    proof_file = models.FileField(upload_to='proofs/', blank=True, null=True)
    score_value = models.FloatField(null=True, blank=True, help_text='e.g. coding score out of 1000')
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.student.full_name} — {self.get_achievement_type_display()}: {self.title}"
