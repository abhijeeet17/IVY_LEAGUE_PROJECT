"""
Models for the Opportunities Module.

This module stores all extracted Ivy League opportunities including
research internships, scholarships, hackathons, workshops, conferences, etc.
"""

from django.db import models
from django.utils import timezone


class University(models.Model):
    """Represents an Ivy League or top-tier university."""
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, blank=True)
    website = models.URLField()
    logo_url = models.URLField(blank=True)
    country = models.CharField(max_length=100, default='USA')
    rank = models.PositiveIntegerField(null=True, blank=True, help_text='QS World Ranking')

    class Meta:
        verbose_name_plural = 'Universities'
        ordering = ['name']

    def __str__(self):
        return self.name


class Opportunity(models.Model):
    """
    Core model representing a single opportunity extracted from
    an Ivy League university website.
    """

    DOMAIN_CHOICES = [
        ('AI', 'Artificial Intelligence'),
        ('ML', 'Machine Learning'),
        ('CS', 'Computer Science'),
        ('BIO', 'Biomedical & Healthcare'),
        ('ECE', 'Electrical & Computer Engineering'),
        ('ME', 'Mechanical Engineering'),
        ('LAW', 'Law & Policy'),
        ('BUS', 'Business & Finance'),
        ('SOC', 'Social Sciences'),
        ('PHY', 'Physics'),
        ('MATH', 'Mathematics & Statistics'),
        ('ENV', 'Environmental Science'),
        ('DS', 'Data Science'),
        ('CYB', 'Cybersecurity'),
        ('OTH', 'Other'),
    ]

    TYPE_CHOICES = [
        ('RESEARCH', 'Research Internship'),
        ('SCHOLARSHIP', 'Scholarship'),
        ('WORKSHOP', 'Workshop'),
        ('HACKATHON', 'Hackathon'),
        ('CONFERENCE', 'Conference'),
        ('FELLOWSHIP', 'Fellowship'),
        ('COMPETITION', 'Competition'),
        ('SEMINAR', 'Seminar'),
        ('EXCHANGE', 'Exchange Program'),
        ('GRANT', 'Grant'),
        ('OTHER', 'Other'),
    ]

    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('CLOSING_SOON', 'Closing Soon'),
        ('CLOSED', 'Closed'),
        ('UPCOMING', 'Upcoming'),
    ]

    # Core fields
    title = models.CharField(max_length=500)
    description = models.TextField()
    university = models.ForeignKey(
        University,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='opportunities'
    )
    university_name = models.CharField(max_length=200, blank=True)  # fallback if no FK

    # Classification (filled by AI classifier)
    domain = models.CharField(max_length=20, choices=DOMAIN_CHOICES, default='OTH')
    opportunity_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='OTHER')
    domain_confidence = models.FloatField(default=0.0, help_text='Classifier confidence 0-1')

    # Source tracking
    source_url = models.URLField(max_length=1000)
    source_page = models.URLField(max_length=1000, blank=True)
    extracted_at = models.DateTimeField(default=timezone.now)
    last_checked = models.DateTimeField(default=timezone.now)

    # Deadline and eligibility
    deadline = models.DateField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')

    # Requirements
    eligibility = models.TextField(blank=True)
    stipend = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=300, blank=True)
    is_remote = models.BooleanField(default=False)
    required_skills = models.TextField(blank=True)

    # Application
    application_url = models.URLField(max_length=1000, blank=True)
    has_auto_apply = models.BooleanField(default=False)

    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    applicants_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)

    # Hash for deduplication
    content_hash = models.CharField(max_length=64, unique=True, db_index=True)

    class Meta:
        ordering = ['-extracted_at']
        indexes = [
            models.Index(fields=['domain']),
            models.Index(fields=['opportunity_type']),
            models.Index(fields=['status']),
            models.Index(fields=['deadline']),
            models.Index(fields=['extracted_at']),
        ]

    def __str__(self):
        return f"{self.title} — {self.university_name}"

    @property
    def days_until_deadline(self):
        if self.deadline:
            delta = self.deadline - timezone.now().date()
            return delta.days
        return None

    @property
    def is_closing_soon(self):
        days = self.days_until_deadline
        return days is not None and 0 <= days <= 7


class ScraperLog(models.Model):
    """
    Logs every scraper run for monitoring and debugging.
    Tracks which URLs were scraped, how many opportunities were found,
    errors encountered, and timing information.
    """

    STATUS_CHOICES = [
        ('SUCCESS', 'Success'),
        ('PARTIAL', 'Partial Success'),
        ('FAILED', 'Failed'),
        ('RUNNING', 'Running'),
    ]

    university_name = models.CharField(max_length=200)
    url_scraped = models.URLField(max_length=1000)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='RUNNING')
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.FloatField(null=True, blank=True)
    opportunities_found = models.PositiveIntegerField(default=0)
    new_opportunities = models.PositiveIntegerField(default=0)
    updated_opportunities = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)
    http_status_code = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"Scrape: {self.university_name} @ {self.started_at:%Y-%m-%d %H:%M} [{self.status}]"


class OpportunityAlert(models.Model):
    """
    User-defined alerts for specific opportunity types or domains.
    When a new matching opportunity is found, the user is notified.
    """
    user = models.ForeignKey(
        'students.StudentProfile',
        on_delete=models.CASCADE,
        related_name='alerts'
    )
    domain = models.CharField(max_length=20, blank=True)
    opportunity_type = models.CharField(max_length=20, blank=True)
    keywords = models.CharField(max_length=500, blank=True, help_text='Comma-separated keywords')
    university = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_triggered = models.DateTimeField(null=True, blank=True)
    trigger_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Alert for {self.user} — {self.domain or 'All domains'}"


class Application(models.Model):
    """Tracks student applications to opportunities."""

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
        ('UNDER_REVIEW', 'Under Review'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('WAITLISTED', 'Waitlisted'),
    ]

    student = models.ForeignKey(
        'students.StudentProfile',
        on_delete=models.CASCADE,
        related_name='applications'
    )
    opportunity = models.ForeignKey(
        Opportunity,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    applied_at = models.DateTimeField(null=True, blank=True)
    cover_letter = models.TextField(blank=True)
    auto_submitted = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'opportunity']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student} → {self.opportunity.title[:50]}"
