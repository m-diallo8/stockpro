from django.contrib import admin
from .models import Project, Milestone, Task, TaskComment

class MilestoneInline(admin.TabularInline):
    model = Milestone
    extra = 1

class TaskInline(admin.TabularInline):
    model = Task
    extra = 0
    fields = ['name', 'status', 'priority', 'assigned_to', 'due_date']

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'priority', 'manager', 'progress', 'start_date', 'end_date']
    list_filter = ['status', 'priority']
    search_fields = ['name']
    inlines = [MilestoneInline, TaskInline]

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'status', 'priority', 'assigned_to', 'due_date']
    list_filter = ['status', 'priority']
    search_fields = ['name', 'project__name']

@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'due_date', 'is_completed']
    list_filter = ['is_completed']

@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ['task', 'author', 'created_at']