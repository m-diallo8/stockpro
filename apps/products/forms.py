"""
Forms for product management.
"""
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Product, Category, Brand, Unit, ProductImage


class ProductForm(forms.ModelForm):
    """
    Form for creating and updating products.
    """
    class Meta:
        model = Product
        fields = [
            'name', 'short_description', 'description',
            'category', 'brand', 'unit',
            'barcode',
            'cost_price', 'selling_price', 'wholesale_price',
            'tax_rate', 'max_discount',
            'min_stock', 'max_stock',
            'weight', 'length', 'width', 'height',
            'image', 'status', 'is_featured',
            'internal_notes',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du produit'
            }),
            'short_description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Description courte (300 caractères max)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Description détaillée du produit'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'brand': forms.Select(attrs={
                'class': 'form-select'
            }),
            'unit': forms.Select(attrs={
                'class': 'form-select'
            }),
            'barcode': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Code-barres EAN-13 ou CODE-128'
            }),
            'cost_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '0.01'
            }),
            'selling_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '0.01'
            }),
            'wholesale_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '0.01'
            }),
            'tax_rate': forms.Select(attrs={
                'class': 'form-select'
            }),
            'max_discount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '0.01'
            }),
            'min_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0'
            }),
            'max_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '100'
            }),
            'weight': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.000',
                'step': '0.001'
            }),
            'length': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'width': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'height': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'is_featured': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'internal_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Notes internes (non visibles par les clients)'
            }),
        }
    
    def clean_selling_price(self):
        """Validate selling price is greater than cost price."""
        cost_price = self.cleaned_data.get('cost_price')
        selling_price = self.cleaned_data.get('selling_price')
        
        if cost_price and selling_price and selling_price < cost_price:
            raise forms.ValidationError(
                _('Le prix de vente doit être supérieur au prix d\'achat.')
            )
        return selling_price
    
    def clean_barcode(self):
        """Validate barcode uniqueness (case-insensitive)."""
        barcode = self.cleaned_data.get('barcode')
        if barcode:
            # Check if barcode already exists (excluding current instance)
            qs = Product.objects.filter(barcode__iexact=barcode)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(
                    _('Ce code-barres est déjà utilisé par un autre produit.')
                )
        return barcode


class ProductImageForm(forms.ModelForm):
    """
    Form for adding product images.
    """
    class Meta:
        model = ProductImage
        fields = ['image', 'caption', 'is_primary']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'caption': forms.TextInput(attrs={'class': 'form-control'}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CategoryForm(forms.ModelForm):
    """
    Form for categories.
    """
    class Meta:
        model = Category
        fields = ['name', 'parent', 'description', 'icon', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de la catégorie'
            }),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'bi-box'
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class BrandForm(forms.ModelForm):
    """
    Form for brands.
    """
    class Meta:
        model = Brand
        fields = ['name', 'description', 'logo', 'website', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de la marque'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'logo': forms.FileInput(attrs={'class': 'form-control'}),
            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://...'
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class UnitForm(forms.ModelForm):
    """
    Form for units.
    """
    class Meta:
        model = Unit
        fields = ['name', 'symbol', 'type', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Kilogramme'
            }),
            'symbol': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: kg'
            }),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }