"""
Forms for supplier management.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Supplier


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
            'company_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Raison sociale'}),
            'contact_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du contact principal'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone principal'}),
            'phone2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone secondaire'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Adresse complète'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ville'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pays'}),
            'tax_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro fiscal'}),
            'registration_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'RCCM'}),
            'bank_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de la banque'}),
            'bank_account': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'N° compte bancaire'}),
            'payment_terms': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 30 jours, à la livraison'}),
            'credit_limit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes internes'}),
        }