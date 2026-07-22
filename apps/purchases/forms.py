"""
Forms for purchase management.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import PurchaseOrder, PurchaseItem, PurchasePayment
from apps.suppliers.models import Supplier


class PurchaseOrderForm(forms.ModelForm):
    """Form for creating/editing purchase orders."""
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'supplier', 'warehouse', 'status',
            'order_date', 'expected_date',
            'discount', 'shipping_cost', 'tax_amount',
            'notes', 'internal_notes', 'supplier_invoice'
        ]
        widgets = {
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'order_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expected_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'discount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'shipping_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'tax_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'internal_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'supplier_invoice': forms.TextInput(attrs={'class': 'form-control'}),
        }


class PurchaseItemForm(forms.ModelForm):
    """Form for adding items to a purchase order."""
    
    class Meta:
        model = PurchaseItem
        fields = ['product', 'quantity', 'unit_price', 'notes']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.TextInput(attrs={'class': 'form-control'}),
        }


class PurchaseReceiptForm(forms.Form):
    """Form for receiving items."""
    item_id = forms.IntegerField(widget=forms.HiddenInput())
    quantity_received = forms.IntegerField(
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '0'})
    )


class PurchasePaymentForm(forms.ModelForm):
    """Form for supplier payments."""
    
    class Meta:
        model = PurchasePayment
        fields = ['amount', 'payment_date', 'payment_method', 'reference', 'notes']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'reference': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    
    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount and amount <= 0:
            raise forms.ValidationError(_('Le montant doit être supérieur à 0.'))
        return amount


class SupplierForm(forms.ModelForm):
    """Form for suppliers."""
    
    class Meta:
        model = Supplier
        fields = [
            'company_name', 'contact_name',
            'email', 'phone', 'phone2',
            'address', 'city', 'country',
            'tax_id', 'registration_number',
            'bank_name', 'bank_account',
            'payment_terms', 'credit_limit',
            'is_active', 'notes'
        ]
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'phone2': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'tax_id': forms.TextInput(attrs={'class': 'form-control'}),
            'registration_number': forms.TextInput(attrs={'class': 'form-control'}),
            'bank_name': forms.TextInput(attrs={'class': 'form-control'}),
            'bank_account': forms.TextInput(attrs={'class': 'form-control'}),
            'payment_terms': forms.TextInput(attrs={'class': 'form-control'}),
            'credit_limit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }