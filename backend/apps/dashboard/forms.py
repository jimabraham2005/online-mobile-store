from django import forms
from products.models import Product, Category
from orders.models import Order


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'brand', 'category', 'price', 'discount_price',
            'stock', 'description', 'image', 'is_featured', 'is_active',
            'processor', 'ram', 'storage', 'display', 'camera',
            'battery', 'os', 'color', 'warranty'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'brand': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'discount_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'processor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Snapdragon 8 Gen 3'}),
            'ram': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 12GB'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 256GB'}),
            'display': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 6.7" AMOLED 120Hz'}),
            'camera': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 50MP + 48MP + 32MP'}),
            'battery': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 5000 mAh'}),
            'os': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Android 14'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Titanium Black'}),
            'warranty': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 1 Year Official'}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'icon', 'image', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. bi-phone or bi-laptop'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class RestockForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Units to add'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Restock invoice or batch note'})
    )


class OrderStatusUpdateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status', 'notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
