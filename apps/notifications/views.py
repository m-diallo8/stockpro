"""
Views for notifications.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone

from .models import Notification


@login_required
def notification_list(request):
    """Display all notifications for the user."""
    notifications = request.user.notifications.all()[:50]
    
    context = {
        'title': 'Notifications',
        'notifications': notifications,
        'unread_count': Notification.get_unread_count(request.user),
    }
    return render(request, 'notifications/notification_list.html', context)


@login_required
def mark_as_read(request, pk):
    """Mark a notification as read."""
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.read_at = timezone.now()
    notification.save()
    
    if notification.link:
        return redirect(notification.link)
    return redirect('notifications:list')


@login_required
def mark_all_read(request):
    """Mark all notifications as read."""
    request.user.notifications.filter(is_read=False).update(
        is_read=True,
        read_at=timezone.now()
    )
    return redirect('notifications:list')


@login_required
def get_unread_count(request):
    """API endpoint to get unread count (for navbar badge)."""
    count = Notification.get_unread_count(request.user)
    return JsonResponse({'count': count})


@login_required
def get_unread_notifications(request):
    """API endpoint to get unread notifications (for dropdown)."""
    notifications = request.user.notifications.filter(is_read=False)[:5]
    data = [{
        'id': n.id,
        'title': n.title,
        'message': n.message,
        'type': n.notification_type,
        'created_at': n.created_at.strftime('%d/%m/%Y %H:%M'),
        'link': n.link,
    } for n in notifications]
    return JsonResponse({'notifications': data, 'count': len(data)})