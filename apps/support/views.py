from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Ticket, TicketReply, KnowledgeArticle

@login_required
def ticket_list(request):
    tickets = Ticket.objects.select_related('customer').all()[:50]
    return render(request, 'support/ticket_list.html', {'title': 'Tickets', 'tickets': tickets})

@login_required
def ticket_create(request):
    if request.method == 'POST':
        ticket = Ticket(
            customer_id=request.POST.get('customer'),
            subject=request.POST.get('subject'),
            description=request.POST.get('description'),
            priority=request.POST.get('priority', 'MEDIUM'),
            category=request.POST.get('category', ''),
            created_by=request.user
        )
        ticket.save()
        messages.success(request, 'Ticket créé avec succès !')
        return redirect('support:ticket_list')
    from apps.customers.models import Customer
    customers = Customer.objects.filter(is_active=True)
    return render(request, 'support/ticket_form.html', {'title': 'Nouveau Ticket', 'customers': customers})

@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    replies = ticket.replies.all()
    if request.method == 'POST':
        reply = TicketReply(
            ticket=ticket,
            author=request.user,
            content=request.POST.get('content'),
            is_internal=request.POST.get('is_internal') == 'on'
        )
        reply.save()
        messages.success(request, 'Réponse ajoutée.')
        return redirect('support:ticket_detail', pk=ticket.pk)
    return render(request, 'support/ticket_detail.html', {'title': ticket.subject, 'ticket': ticket, 'replies': replies})

@login_required
def kb_list(request):
    articles = KnowledgeArticle.objects.filter(is_published=True)
    return render(request, 'support/kb_list.html', {'title': 'Base de connaissances', 'articles': articles})