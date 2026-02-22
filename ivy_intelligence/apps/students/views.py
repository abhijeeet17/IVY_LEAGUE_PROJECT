"""Views for student registration, login, profile management."""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse

from .models import StudentProfile, AcademicAchievement


def student_register(request):
    """Student registration view."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        full_name = request.POST.get('full_name', '').strip()

        # Basic validation
        if not all([username, email, password, full_name]):
            messages.error(request, "All fields are required.")
            return render(request, 'students/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return render(request, 'students/register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, 'students/register.html')

        # Create user and profile
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=full_name.split()[0] if full_name else '',
            last_name=' '.join(full_name.split()[1:]) if len(full_name.split()) > 1 else '',
        )
        StudentProfile.objects.create(user=user, full_name=full_name)

        login(request, user)
        messages.success(request, f"Welcome, {full_name}! Your account is ready.")
        return redirect('dashboard')

    return render(request, 'students/register.html')


def student_login(request):
    """Student login view."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', '/dashboard/')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'students/login.html')


@login_required
def student_logout(request):
    logout(request)
    return redirect('/')


@login_required
def profile_view(request, username=None):
    """View a student's public profile."""
    if username:
        user = get_object_or_404(User, username=username)
    else:
        user = request.user

    profile = get_object_or_404(StudentProfile, user=user)
    achievements = AcademicAchievement.objects.filter(student=profile).order_by('-date')

    try:
        from ivy_intelligence.apps.incoscore.models import InCoScore
        incoscore = InCoScore.objects.get(student=profile)
    except Exception:
        incoscore = None

    context = {
        'profile': profile,
        'achievements': achievements,
        'incoscore': incoscore,
        'is_own_profile': user == request.user,
    }
    return render(request, 'students/profile.html', context)


@login_required
def profile_edit(request):
    """Edit own profile."""
    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        profile = StudentProfile.objects.create(
            user=request.user,
            full_name=request.user.get_full_name() or request.user.username
        )

    if request.method == 'POST':
        profile.full_name = request.POST.get('full_name', profile.full_name)
        profile.bio = request.POST.get('bio', '')
        profile.phone = request.POST.get('phone', '')
        profile.location = request.POST.get('location', '')
        profile.linkedin_url = request.POST.get('linkedin_url', '')
        profile.github_url = request.POST.get('github_url', '')
        profile.university_name = request.POST.get('university_name', '')
        profile.degree = request.POST.get('degree', '')
        profile.major = request.POST.get('major', '')
        profile.year_of_study = request.POST.get('year_of_study', '')
        profile.skills = request.POST.get('skills', '')
        profile.interests = request.POST.get('interests', '')

        cgpa_str = request.POST.get('cgpa', '')
        if cgpa_str:
            try:
                profile.cgpa = float(cgpa_str)
            except ValueError:
                pass

        if 'resume' in request.FILES:
            profile.resume = request.FILES['resume']

        if 'profile_picture' in request.FILES:
            profile.profile_picture = request.FILES['profile_picture']

        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('students:profile')

    context = {
        'profile': profile,
        'degree_choices': StudentProfile.DEGREE_CHOICES,
        'year_choices': StudentProfile.YEAR_CHOICES,
    }
    return render(request, 'students/profile_edit.html', context)


@login_required
def add_achievement(request):
    """Add an academic achievement."""
    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        return redirect('students:profile_edit')

    if request.method == 'POST':
        achievement_type = request.POST.get('achievement_type')
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '')
        organization = request.POST.get('organization', '')
        proof_url = request.POST.get('proof_url', '')

        if not title:
            messages.error(request, "Title is required.")
        else:
            achievement = AcademicAchievement.objects.create(
                student=profile,
                achievement_type=achievement_type,
                title=title,
                description=description,
                organization=organization,
                proof_url=proof_url,
            )

            # Update InCoScore
            try:
                from ivy_intelligence.apps.incoscore.engine import recalculate_incoscore
                recalculate_incoscore(profile)
            except Exception:
                pass

            messages.success(request, "Achievement added! Your InCoScore has been updated.")
            return redirect('students:profile')

    context = {
        'achievement_choices': AcademicAchievement.ACHIEVEMENT_TYPE_CHOICES,
    }
    return render(request, 'students/add_achievement.html', context)


def api_student_profile(request, username):
    """JSON API for student profile (used by mobile app)."""
    user = get_object_or_404(User, username=username)
    profile = get_object_or_404(StudentProfile, user=user)

    data = {
        'username': user.username,
        'full_name': profile.full_name,
        'bio': profile.bio,
        'university': profile.university_name,
        'degree': profile.degree,
        'major': profile.major,
        'skills': profile.skills_list,
        'interests': profile.interests_list,
        'github': profile.github_url,
        'linkedin': profile.linkedin_url,
    }
    return JsonResponse(data)
