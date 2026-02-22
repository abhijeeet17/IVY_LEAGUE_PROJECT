from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils import timezone

from .models import Opportunity, ScraperLog, Application
from ivy_intelligence.apps.students.models import StudentProfile


def opportunity_list(request):

    today = timezone.now().date()

    queryset = (
        Opportunity.objects
        .select_related("university")
        .filter(
            Q(deadline__gte=today) | Q(deadline__isnull=True)
        )
        .exclude(status__iexact="CLOSED")
    )

    domain = request.GET.get("domain", "")
    opp_type = request.GET.get("type", "")
    university = request.GET.get("university", "")
    search = request.GET.get("search", "")
    sort = request.GET.get("sort", "-extracted_at")

    if domain:
        queryset = queryset.filter(domain=domain)

    if opp_type:
        queryset = queryset.filter(opportunity_type=opp_type)

    if university:
        queryset = queryset.filter(university_name__icontains=university)

    if search:
        queryset = queryset.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(required_skills__icontains=search)
        )

    valid_sorts = ["-extracted_at", "deadline", "-views_count", "title"]
    if sort in valid_sorts:
        queryset = queryset.order_by(sort)
    else:
        queryset = queryset.order_by("-extracted_at")

    paginator = Paginator(queryset, 15)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    all_universities = (
        Opportunity.objects
        .values_list("university_name", flat=True)
        .distinct()
        .order_by("university_name")
    )

    context = {
        "page_obj": page_obj,
        "total_count": queryset.count(),
        "domain_choices": Opportunity.DOMAIN_CHOICES,
        "type_choices": Opportunity.TYPE_CHOICES,
        "all_universities": all_universities,
        "selected_domain": domain,
        "selected_type": opp_type,
        "selected_university": university,
        "search_query": search,
        "current_sort": sort,
    }

    return render(request, "opportunities/list.html", context)


def opportunity_detail(request, pk):

    opportunity = get_object_or_404(
        Opportunity.objects.select_related("university"),
        pk=pk
    )

    Opportunity.objects.filter(pk=pk).update(
        views_count=opportunity.views_count + 1
    )

    has_applied = False
    application = None

    if request.user.is_authenticated:
        try:
            profile = StudentProfile.objects.get(user=request.user)
            application = Application.objects.filter(
                student=profile,
                opportunity=opportunity
            ).first()
            has_applied = application is not None
        except StudentProfile.DoesNotExist:
            pass

    related = (
        Opportunity.objects
        .filter(domain=opportunity.domain)
        .exclude(pk=pk)
        .order_by("-extracted_at")[:5]
    )

    context = {
        "opportunity": opportunity,
        "has_applied": has_applied,
        "application": application,
        "related": related,
    }

    return render(request, "opportunities/detail.html", context)


@login_required
def apply_to_opportunity(request, pk):

    opportunity = get_object_or_404(Opportunity, pk=pk)

    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, "Please complete your profile before applying.")
        return redirect("students:profile_edit")

    if request.method == "POST":

        application, created = Application.objects.get_or_create(
            student=profile,
            opportunity=opportunity,
            defaults={
                "cover_letter": request.POST.get("cover_letter", ""),
                "status": "SUBMITTED",
                "applied_at": timezone.now(),
            }
        )

        if created:
            try:
                from ivy_intelligence.apps.incoscore.engine import update_score_on_action
                update_score_on_action(profile, "application_submitted")
            except Exception:
                pass

            messages.success(
                request,
                f"Applied to '{opportunity.title}' successfully!"
            )
        else:
            messages.info(request, "You already applied.")

    return redirect("opportunities:detail", pk=pk)


@login_required
def my_applications(request):

    try:
        profile = StudentProfile.objects.get(user=request.user)
        applications = (
            Application.objects
            .filter(student=profile)
            .select_related("opportunity")
            .order_by("-created_at")
        )
    except StudentProfile.DoesNotExist:
        applications = []

    return render(
        request,
        "opportunities/my_applications.html",
        {"applications": applications}
    )


@login_required
def scraper_status(request):

    if not request.user.is_staff:
        return redirect("opportunities:list")

    logs = ScraperLog.objects.order_by("-started_at")[:50]

    stats = {
        "total_opportunities": Opportunity.objects.count(),
        "active_opportunities": Opportunity.objects.exclude(
            status__iexact="CLOSED"
        ).count(),
        "universities_monitored": Opportunity.objects.values(
            "university_name"
        ).distinct().count(),
        "last_scrape": logs.first(),
    }

    return render(
        request,
        "opportunities/scraper_status.html",
        {
            "logs": logs,
            "stats": stats,
        }
    )


@login_required
@require_POST
def trigger_scrape(request):

    if not request.user.is_staff:
        return JsonResponse({"error": "Permission denied"}, status=403)

    try:
        from ivy_intelligence.apps.opportunities.scraper import run_scraper
        import threading
        threading.Thread(target=run_scraper, daemon=True).start()
        return JsonResponse({"status": "Scrape started"})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def api_opportunities_json(request):

    domain = request.GET.get("domain")
    opp_type = request.GET.get("type")
    limit = min(int(request.GET.get("limit", 20)), 100)
    offset = int(request.GET.get("offset", 0))

    qs = Opportunity.objects.exclude(status__iexact="CLOSED")

    if domain:
        qs = qs.filter(domain=domain)

    if opp_type:
        qs = qs.filter(opportunity_type=opp_type)

    total = qs.count()

    items = qs.order_by("-extracted_at")[offset:offset + limit]

    return JsonResponse({
        "count": total,
        "next_offset": offset + limit if offset + limit < total else None,
        "results": [
            {
                "id": o.pk,
                "title": o.title,
                "university": o.university_name,
                "domain": o.domain,
                "domain_label": o.get_domain_display(),
                "type": o.opportunity_type,
                "type_label": o.get_opportunity_type_display(),
                "deadline": str(o.deadline) if o.deadline else None,
                "source_url": o.source_url,
                "status": o.status,
                "views": o.views_count,
            }
            for o in items
        ]
    })