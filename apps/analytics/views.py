from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def analytics_dashboard(request):
    """Dashboard Analytics & Machine Learning"""
    from .forecasting import SalesForecast
    
    # Données réelles si disponibles
    try:
        reorder_suggestions = SalesForecast.suggest_reorder()
        abc_analysis = SalesForecast.abc_analysis()
    except:
        reorder_suggestions = []
        abc_analysis = []
    
    context = {
        'title': 'Analytics & ML',
        'reorder_suggestions': reorder_suggestions,
        'abc_analysis': abc_analysis,
    }
    return render(request, 'analytics/dashboard.html', context)