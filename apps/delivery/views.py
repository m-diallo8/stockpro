from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import DeliveryZone, Delivery, DeliveryTour

@login_required
def delivery_list(request):
    deliveries = Delivery.objects.all()[:50]
    return render(request, 'delivery/delivery_list.html', {'title': 'Livraisons', 'deliveries': deliveries})

@login_required
def delivery_create(request):
    if request.method == 'POST':
        delivery = Delivery(
            sale_id=request.POST.get('sale'),
            zone_id=request.POST.get('zone') or None,
            address=request.POST.get('address'),
            contact_name=request.POST.get('contact_name'),
            contact_phone=request.POST.get('contact_phone'),
            scheduled_date=request.POST.get('scheduled_date') or None,
            notes=request.POST.get('notes', ''),
            created_by=request.user
        )
        delivery.save()
        messages.success(request, 'Livraison créée avec succès !')
        return redirect('delivery:list')
    zones = DeliveryZone.objects.filter(is_active=True)
    return render(request, 'delivery/delivery_form.html', {'title': 'Nouvelle Livraison', 'zones': zones})

@login_required
def zone_list(request):
    zones = DeliveryZone.objects.all()
    return render(request, 'delivery/zone_list.html', {'title': 'Zones de livraison', 'zones': zones})

@login_required
def zone_create(request):
    if request.method == 'POST':
        zone = DeliveryZone(
            name=request.POST.get('name'),
            fee=request.POST.get('fee', 0),
            estimated_days=request.POST.get('estimated_days', 1),
            created_by=request.user
        )
        zone.save()
        messages.success(request, 'Zone créée avec succès !')
        return redirect('delivery:zone_list')
    return render(request, 'delivery/zone_form.html', {'title': 'Nouvelle Zone'})

@login_required
def tour_list(request):
    tours = DeliveryTour.objects.all()[:30]
    return render(request, 'delivery/tour_list.html', {'title': 'Tournées', 'tours': tours})