from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Post, Comment, PostLike
from itertools import chain
from .models import IvyNews


def post_list(request):
    student_posts = Post.objects.select_related('author__user').all()
    ivy_news = IvyNews.objects.all()

    combined_feed = sorted(
        chain(student_posts, ivy_news),
        key=lambda obj: obj.created_at if hasattr(obj, "created_at") else obj.published_at,
        reverse=True
    )

    return render(request, "community/post_list.html", {
        "feed_items": combined_feed
    })

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.select_related('author__user').all()
    context = {'post': post, 'comments': comments}
    return render(request, 'community/post_detail.html', context)


@login_required
def create_post(request):
    try:
        from ivy_intelligence.apps.students.models import StudentProfile
        profile = StudentProfile.objects.get(user=request.user)
    except Exception:
        return redirect('students:profile_edit')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        domain_tag = request.POST.get('domain_tag', '')

        if title and content:
            post = Post.objects.create(
                author=profile,
                title=title,
                content=content,
                domain_tag=domain_tag,
            )
            try:
                from ivy_intelligence.apps.incoscore.engine import update_score_on_action
                update_score_on_action(profile, 'post_created')
            except Exception:
                pass
            messages.success(request, "Post created!")
            return redirect('community:post_detail', pk=post.pk)

    return render(request, 'community/create_post.html')


@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        try:
            from ivy_intelligence.apps.students.models import StudentProfile
            profile = StudentProfile.objects.get(user=request.user)
            content = request.POST.get('content', '').strip()
            if content:
                Comment.objects.create(post=post, author=profile, content=content)
        except Exception:
            pass
    return redirect('community:post_detail', pk=pk)


@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    try:
        from ivy_intelligence.apps.students.models import StudentProfile
        profile = StudentProfile.objects.get(user=request.user)
        like, created = PostLike.objects.get_or_create(post=post, student=profile)
        if created:
            Post.objects.filter(pk=pk).update(likes_count=post.likes_count + 1)
    except Exception:
        pass
    return redirect('community:post_detail', pk=pk)
