"""
InCoScore — Intelligent Competency Score Model
"""

from django.db import models


class InCoScore(models.Model):
    """Tracks the total InCoScore for each student."""

    student = models.OneToOneField(
        'students.StudentProfile',
        on_delete=models.CASCADE,
        related_name='incoscore'
    )
    total_score = models.FloatField(default=0.0)
    hackathon_points = models.FloatField(default=0.0)
    internship_points = models.FloatField(default=0.0)
    research_points = models.FloatField(default=0.0)
    competition_points = models.FloatField(default=0.0)
    coding_points = models.FloatField(default=0.0)
    community_points = models.FloatField(default=0.0)
    rank = models.PositiveIntegerField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-total_score']

    def __str__(self):
        return f"{self.student.full_name}: {self.total_score:.1f} pts"
