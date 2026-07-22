"""
Views for Project Management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

from .models import Project, Milestone, Task, TaskComment


@login_required
def project_dashboard(request):
    """Project management dashboard."""
    projects = Project.objects.all()
    active_projects = projects.filter(status='IN_PROGRESS').count()
    completed_projects = projects.filter(status='COMPLETED').count()
    total_tasks = Task.objects.count()
    my_tasks = Task.objects.filter(assigned_to=request.user, status__in=['TODO', 'IN_PROGRESS'])[:10]
    
    context = {
        'title': 'Gestion de Projets',
        'projects': projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'total_tasks': total_tasks,
        'my_tasks': my_tasks,
    }
    return render(request, 'projects/dashboard.html', context)


# ============================================
# PROJECTS
# ============================================

@login_required
def project_list(request):
    projects = Project.objects.all()
    context = {'title': 'Projets', 'projects': projects}
    return render(request, 'projects/project_list.html', context)


@login_required
def project_create(request):
    if request.method == 'POST':
        project = Project(
            name=request.POST.get('name'),
            description=request.POST.get('description', ''),
            priority=request.POST.get('priority', 'MEDIUM'),
            status=request.POST.get('status', 'PLANNED'),
            start_date=request.POST.get('start_date') or None,
            end_date=request.POST.get('end_date') or None,
            budget=request.POST.get('budget', 0),
            manager_id=request.POST.get('manager') or None,
            color=request.POST.get('color', '#2563eb'),
            created_by=request.user,
        )
        project.save()
        messages.success(request, _('Projet créé avec succès !'))
        return redirect('projects:project_detail', pk=project.pk)
    
    from apps.accounts.models import User
    users = User.objects.filter(is_active=True)
    return render(request, 'projects/project_form.html', {
        'title': 'Nouveau Projet',
        'users': users,
    })


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project.objects.prefetch_related('milestones', 'tasks', 'team_members'), pk=pk)
    milestones = project.milestones.all()
    tasks = project.tasks.select_related('assigned_to').all()
    
    # Stats
    todo_count = tasks.filter(status='TODO').count()
    in_progress_count = tasks.filter(status='IN_PROGRESS').count()
    done_count = tasks.filter(status='DONE').count()
    
    context = {
        'title': project.name,
        'project': project,
        'milestones': milestones,
        'tasks': tasks,
        'todo_count': todo_count,
        'in_progress_count': in_progress_count,
        'done_count': done_count,
    }
    return render(request, 'projects/project_detail.html', context)


# ============================================
# TASKS
# ============================================

@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    
    if request.method == 'POST':
        task = Task(
            project=project,
            name=request.POST.get('name'),
            description=request.POST.get('description', ''),
            priority=request.POST.get('priority', 'MEDIUM'),
            status=request.POST.get('status', 'TODO'),
            assigned_to_id=request.POST.get('assigned_to') or None,
            due_date=request.POST.get('due_date') or None,
            estimated_hours=request.POST.get('estimated_hours', 0),
            milestone_id=request.POST.get('milestone') or None,
            created_by=request.user,
        )
        task.save()
        messages.success(request, _('Tâche créée avec succès !'))
        return redirect('projects:project_detail', pk=project.pk)
    
    from apps.accounts.models import User
    users = User.objects.filter(is_active=True)
    milestones = project.milestones.all()
    
    return render(request, 'projects/task_form.html', {
        'title': 'Nouvelle Tâche',
        'project': project,
        'users': users,
        'milestones': milestones,
    })


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task.objects.select_related('project', 'assigned_to', 'milestone'), pk=pk)
    comments = task.comments.select_related('author').all()
    subtasks = task.subtasks.all()
    
    if request.method == 'POST':
        # Add comment
        content = request.POST.get('content')
        if content:
            TaskComment.objects.create(
                task=task,
                author=request.user,
                content=content
            )
            messages.success(request, _('Commentaire ajouté.'))
        return redirect('projects:task_detail', pk=task.pk)
    
    context = {
        'title': task.name,
        'task': task,
        'comments': comments,
        'subtasks': subtasks,
    }
    return render(request, 'projects/task_detail.html', context)


@login_required
def task_update_status(request, pk):
    """Quick update task status."""
    task = get_object_or_404(Task, pk=pk)
    new_status = request.GET.get('status', '')
    
    if new_status in dict(Task.Status.choices):
        task.status = new_status
        if new_status == 'DONE':
            task.completed_date = timezone.now()
        task.save()
        messages.success(request, _(f'Tâche mise à jour : {task.get_status_display()}'))
    
    return redirect('projects:project_detail', pk=task.project.pk)


# ============================================
# MILESTONES
# ============================================

@login_required
def milestone_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    
    if request.method == 'POST':
        milestone = Milestone(
            project=project,
            name=request.POST.get('name'),
            description=request.POST.get('description', ''),
            due_date=request.POST.get('due_date'),
            order=request.POST.get('order', 0),
            created_by=request.user,
        )
        milestone.save()
        messages.success(request, _('Jalon créé avec succès !'))
        return redirect('projects:project_detail', pk=project.pk)
    
    return render(request, 'projects/milestone_form.html', {
        'title': 'Nouveau Jalon',
        'project': project,
    })