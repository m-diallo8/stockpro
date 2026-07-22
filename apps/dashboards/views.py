from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import CustomDashboard

@login_required
def dashboard_list(request):
    dashboards = CustomDashboard.objects.filter(user=request.user)
    return render(request, 'dashboards/dashboard_list.html', {'title': 'Tableaux de bord', 'dashboards': dashboards})