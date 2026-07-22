"""
Forms for inventory management.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Warehouse, StockItem, StockMovement
from apps.products.models import Product


class WarehouseForm(forms.ModelForm):
    """
    Form for warehouses.
    """
    class Meta:
        model = Warehouse
        fields = [
            'name', 'code', 'address', 'city', 'phone', 'email',
            'manager_name', 'manager_phone', 'is_active', 'is_default', 'notes'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de l\'entrepôt'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Code unique'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Adresse'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ville'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'manager_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du responsable'}),
            'manager_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone responsable'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes'}),
        }


class StockEntryForm(forms.ModelForm):
    """
    Form for stock entry (incoming stock).
    """
    class Meta:
        model = StockMovement
        fields = ['product', 'warehouse', 'quantity', 'unit_price', 'reference', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'placeholder': 'Quantité'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Prix unitaire'}),
            'reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'N° bon de commande'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Description'}),
        }


class StockExitForm(forms.ModelForm):
    """
    Form for stock exit (outgoing stock).
    """
    class Meta:
        model = StockMovement
        fields = ['product', 'warehouse', 'quantity', 'reference', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'placeholder': 'Quantité'}),
            'reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Référence'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Motif de la sortie'}),
        }
    
    def clean_quantity(self):
        """Validate that enough stock is available."""
        quantity = self.cleaned_data.get('quantity')
        product = self.cleaned_data.get('product')
        warehouse = self.cleaned_data.get('warehouse')
        
        if product and warehouse and quantity:
            stock_item = StockItem.objects.filter(
                product=product, warehouse=warehouse
            ).first()
            
            if not stock_item or stock_item.quantity < quantity:
                current = stock_item.quantity if stock_item else 0
                raise forms.ValidationError(
                    _(f'Stock insuffisant ! Disponible: {current}, Demandé: {quantity}')
                )
        return quantity


class StockTransferForm(forms.ModelForm):
    """
    Form for stock transfer between warehouses.
    """
    class Meta:
        model = StockMovement
        fields = ['product', 'warehouse', 'destination_warehouse', 'quantity', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'destination_warehouse': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'placeholder': 'Quantité à transférer'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Description'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        warehouse = cleaned_data.get('warehouse')
        destination = cleaned_data.get('destination_warehouse')
        
        if warehouse and destination and warehouse == destination:
            raise forms.ValidationError(
                _("L'entrepôt source et destination ne peuvent pas être identiques.")
            )
        return cleaned_data
    
    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        product = self.cleaned_data.get('product')
        warehouse = self.cleaned_data.get('warehouse')
        
        if product and warehouse and quantity:
            stock_item = StockItem.objects.filter(
                product=product, warehouse=warehouse
            ).first()
            
            if not stock_item or stock_item.quantity < quantity:
                current = stock_item.quantity if stock_item else 0
                raise forms.ValidationError(
                    _(f'Stock insuffisant pour le transfert ! Disponible: {current}, Demandé: {quantity}')
                )
        return quantity


class StockAdjustmentForm(forms.ModelForm):
    """
    Form for stock adjustment (inventory count).
    """
    class Meta:
        model = StockMovement
        fields = ['product', 'warehouse', 'quantity', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'warehouse': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'placeholder': 'Quantité réelle'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Raison de l\'ajustement'}),
        }