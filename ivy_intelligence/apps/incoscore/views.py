from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import InCoScore


def leaderboard(request):
    top_students = InCoScore.objects.select_related(
        'student__user'
    ).order_by('-total_score')[:50]
    context = {'top_students': top_students}
    return render(request, 'incoscore/leaderboard.html', context)


@login_required
def my_score(request):
    try:
        from ivy_intelligence.apps.students.models import StudentProfile
        profile = StudentProfile.objects.get(user=request.user)
        incoscore, _ = InCoScore.objects.get_or_create(student=profile)
    except Exception:
        incoscore = None
    return render(request, 'incoscore/my_score.html', {'incoscore': incoscore})
