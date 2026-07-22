"""
Forms for invoice management.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Invoice, InvoiceItem


class InvoiceForm(forms.ModelForm):
    """Form for creating/editing invoices."""
    
    class Meta:
        model = Invoice
        fields = [
            'customer', 'invoice_type', 'invoice_date', 'due_date',
            'discount', 'tax_rate', 'notes', 'footer_text'
        ]
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'invoice_type': forms.Select(attrs={'class': 'form-select'}),
            'invoice_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'discount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'tax_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'footer_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class InvoiceItemForm(forms.ModelForm):
    """Form for adding items to an invoice."""
    
    class Meta:
        model = InvoiceItem
        fields = ['description', 'quantity', 'unit_price', 'discount']
        widgets = {
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'discount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }