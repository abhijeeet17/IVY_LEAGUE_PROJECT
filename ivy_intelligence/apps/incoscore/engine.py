"""
InCoScore Calculation Engine
Recalculates total score from all achievements.
"""

import logging
from django.conf import settings

logger = logging.getLogger(__name__)

# Map achievement types to score weights
ACHIEVEMENT_SCORE_MAP = {
    'HACKATHON_WIN':    settings.INCOSCORE_WEIGHTS.get('hackathon_win', 15),
    'HACKATHON_PART':   settings.INCOSCORE_WEIGHTS.get('hackathon_participate', 5),
    'INTERNSHIP':       settings.INCOSCORE_WEIGHTS.get('internship', 20),
    'RESEARCH_PUB':     settings.INCOSCORE_WEIGHTS.get('research_paper_published', 30),
    'RESEARCH_REV':     settings.INCOSCORE_WEIGHTS.get('research_paper_under_review', 15),
    'COMP_WIN':         settings.INCOSCORE_WEIGHTS.get('competition_win', 15),
    'COMP_PART':        settings.INCOSCORE_WEIGHTS.get('competition_participate', 5),
    'SCHOLARSHIP':      settings.INCOSCORE_WEIGHTS.get('scholarship_received', 20),
    'WORKSHOP':         settings.INCOSCORE_WEIGHTS.get('workshop_attended', 3),
    'CONFERENCE_PRES':  settings.INCOSCORE_WEIGHTS.get('conference_presented', 10),
    'CONFERENCE_ATT':   settings.INCOSCORE_WEIGHTS.get('conference_attended', 3),
    'CODING_SCORE':     0,  # Handled separately by score_value
    'OTHER':            2,
}


def recalculate_incoscore(profile):
    """
    Recalculate InCoScore for a student based on all their achievements.
    Called whenever an achievement is added, edited, or deleted.
    """
    from ivy_intelligence.apps.incoscore.models import InCoScore
    from ivy_intelligence.apps.students.models import AcademicAchievement

    incoscore, _ = InCoScore.objects.get_or_create(student=profile)

    achievements = AcademicAchievement.objects.filter(student=profile)

    hackathon_pts = 0.0
    internship_pts = 0.0
    research_pts = 0.0
    competition_pts = 0.0
    coding_pts = 0.0

    for achievement in achievements:
        a_type = achievement.achievement_type
        base_score = ACHIEVEMENT_SCORE_MAP.get(a_type, 2)

        if a_type in ('HACKATHON_WIN', 'HACKATHON_PART'):
            hackathon_pts += base_score
        elif a_type == 'INTERNSHIP':
            internship_pts += base_score
        elif a_type in ('RESEARCH_PUB', 'RESEARCH_REV'):
            research_pts += base_score
        elif a_type in ('COMP_WIN', 'COMP_PART'):
            competition_pts += base_score
        elif a_type == 'CODING_SCORE' and achievement.score_value:
            coding_pts += (achievement.score_value / 100) * settings.INCOSCORE_WEIGHTS.get('coding_score_per_100', 10)

    # Community contribution
    try:
        from ivy_intelligence.apps.community.models import Post, Comment
        post_count = Post.objects.filter(author=profile).count()
        likes_received = Post.objects.filter(author=profile).aggregate(
            total=__import__('django.db.models', fromlist=['Sum']).Sum('likes_count')
        )['total'] or 0
        community_pts = (
            post_count * settings.INCOSCORE_WEIGHTS.get('community_posts', 1)
            + likes_received * settings.INCOSCORE_WEIGHTS.get('community_likes_received', 0.5)
        )
    except Exception:
        community_pts = 0.0

    total = hackathon_pts + internship_pts + research_pts + competition_pts + coding_pts + community_pts

    incoscore.hackathon_points = round(hackathon_pts, 2)
    incoscore.internship_points = round(internship_pts, 2)
    incoscore.research_points = round(research_pts, 2)
    incoscore.competition_points = round(competition_pts, 2)
    incoscore.coding_points = round(coding_pts, 2)
    incoscore.community_points = round(community_pts, 2)
    incoscore.total_score = round(total, 2)
    incoscore.save()

    # Update ranks
    _update_ranks()
    return incoscore


def _update_ranks():
    """Update rank field for all students based on total_score."""
    from ivy_intelligence.apps.incoscore.models import InCoScore
    for rank, score in enumerate(
        InCoScore.objects.order_by('-total_score'), start=1
    ):
        InCoScore.objects.filter(pk=score.pk).update(rank=rank)


def update_score_on_action(profile, action: str):
    """
    Quick score bump for specific in-app actions (not full recalculation).
    Used for gamification triggers.
    """
    from ivy_intelligence.apps.incoscore.models import InCoScore
    increments = {
        'application_submitted': 1,
        'post_created': 0.5,
        'comment_created': 0.2,
    }
    delta = increments.get(action, 0)
    if delta:
        InCoScore.objects.filter(student=profile).update(
            total_score=__import__('django.db.models', fromlist=['F']).F('total_score') + delta,
            community_points=__import__('django.db.models', fromlist=['F']).F('community_points') + delta,
        )
