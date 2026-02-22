"""
Main Dashboard View
Aggregates all data for the student home dashboard.
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.utils import timezone

from ivy_intelligence.apps.opportunities.models import Opportunity, Application


@login_required
def dashboard(request):
    """
    Central dashboard showing:
    - Personalized opportunity feed
    - Application status
    - InCoScore snapshot
    - Community activity
    - Scraper stats
    """
    user = request.user

    # Get student profile (may not exist for new users)
    profile = None
    incoscore = None
    top_students = []

    try:
        from ivy_intelligence.apps.students.models import StudentProfile
        profile = StudentProfile.objects.get(user=user)

        from ivy_intelligence.apps.incoscore.models import InCoScore
        incoscore, _ = InCoScore.objects.get_or_create(student=profile)

        # Top leaderboard (top 5)
        top_students = (
            InCoScore.objects
            .select_related('student__user')
            .order_by('-total_score')[:5]
        )

    except Exception:
        pass

    # Personalized opportunities
    if profile and profile.interests:
        interest_domains = [d.strip() for d in profile.interests.split(',')]
        personalized_opps = Opportunity.objects.filter(
            domain__in=interest_domains,
            status='OPEN'
        ).order_by('-extracted_at')[:8]
    else:
        personalized_opps = Opportunity.objects.filter(
            status='OPEN'
        ).order_by('-extracted_at')[:8]

    # Closing soon
    closing_soon = Opportunity.objects.filter(
        status='OPEN',
        deadline__lte=timezone.now().date() + timezone.timedelta(days=7),
        deadline__gte=timezone.now().date(),
    ).order_by('deadline')[:5]

    # Stats
    stats = {
        'total_open': Opportunity.objects.filter(status='OPEN').count(),
        'universities': Opportunity.objects.values('university_name').distinct().count(),
        'domains': Opportunity.objects.values('domain').distinct().count(),
        'new_today': Opportunity.objects.filter(
            extracted_at__date=timezone.now().date()
        ).count(),
    }

    # My applications
    my_apps = []
    if profile:
        my_apps = Application.objects.filter(
            student=profile
        ).select_related('opportunity').order_by('-created_at')[:5]

    # Domain distribution for chart
    domain_stats = list(
        Opportunity.objects
        .filter(status='OPEN')
        .values('domain')
        .annotate(count=Count('id'))
        .order_by('-count')[:8]
    )

    context = {
        'profile': profile,
        'incoscore': incoscore,
        'top_students': top_students,
        'personalized_opps': personalized_opps,
        'closing_soon': closing_soon,
        'stats': stats,
        'my_apps': my_apps,
        'domain_stats': domain_stats,
    }
    return render(request, 'base/dashboard.html', context)
