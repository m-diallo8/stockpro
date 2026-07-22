"""
Views for invoice management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.utils.translation import gettext_lazy as _
from django.template.loader import get_template

from .models import Invoice, InvoiceItem
from .forms import InvoiceForm, InvoiceItemForm
from apps.customers.models import Customer


@login_required
def invoice_list(request):
    """Display list of invoices."""
    invoices = Invoice.objects.select_related('customer').all()[:50]
    context = {'title': 'Factures', 'invoices': invoices}
    return render(request, 'invoices/invoice_list.html', context)


@login_required
def invoice_create(request):
    """Create a new invoice."""
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.created_by = request.user
            invoice.status = Invoice.InvoiceStatus.DRAFT
            invoice.save()
            messages.success(request, _(f'Facture {invoice.invoice_number} créée !'))
            return redirect('invoices:invoice_detail', pk=invoice.pk)
    else:
        from datetime import date, timedelta
        form = InvoiceForm(initial={
            'invoice_date': date.today(),
            'due_date': date.today() + timedelta(days=30),
            'tax_rate': 18,
        })
    
    context = {'title': 'Nouvelle Facture', 'form': form}
    return render(request, 'invoices/invoice_form.html', context)


@login_required
def invoice_detail(request, pk):
    """Display invoice details."""
    invoice = get_object_or_404(Invoice.objects.prefetch_related('items'), pk=pk)
    items = invoice.items.all()
    
    context = {
        'title': f'Facture {invoice.invoice_number}',
        'invoice': invoice,
        'items': items,
    }
    return render(request, 'invoices/invoice_detail.html', context)


@login_required
def invoice_add_item(request, pk):
    """Add item to invoice."""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    if request.method == 'POST':
        form = InvoiceItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.invoice = invoice
            item.created_by = request.user
            item.save()
            messages.success(request, _('Article ajouté à la facture.'))
            return redirect('invoices:invoice_detail', pk=invoice.pk)
    else:
        form = InvoiceItemForm()
    
    return render(request, 'invoices/invoice_add_item.html', {
        'title': 'Ajouter un article',
        'form': form,
        'invoice': invoice,
    })


@login_required
def invoice_issue(request, pk):
    """Issue the invoice (change status to ISSUED)."""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    if request.method == 'POST':
        invoice.status = Invoice.InvoiceStatus.ISSUED
        invoice.generate_qr_code()
        invoice.save()
        messages.success(request, _(f'Facture {invoice.invoice_number} émise avec succès !'))
        return redirect('invoices:invoice_detail', pk=invoice.pk)
    
    return render(request, 'invoices/invoice_issue.html', {'invoice': invoice})


@login_required
def invoice_pdf(request, pk):
    """Generate and download invoice as PDF."""
    invoice = get_object_or_404(Invoice.objects.prefetch_related('items'), pk=pk)
    
    # Generate QR code if not exists
    if not invoice.qr_code:
        invoice.generate_qr_code()
    
    items = invoice.items.all()
    
    # Render HTML template
    template = get_template('invoices/invoice_pdf.html')
    html = template.render({
        'invoice': invoice,
        'items': items,
    })
    
    # Generate PDF
    from xhtml2pdf import pisa
    from io import BytesIO
    
    result = BytesIO()
    pdf = pisa.CreatePDF(BytesIO(html.encode('UTF-8')), result)
    
    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        filename = f"Facture_{invoice.invoice_number}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    
    return HttpResponse('Erreur lors de la génération du PDF', status=500)