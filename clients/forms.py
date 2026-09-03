from django import forms
from .models import Client

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['client_id', 'full_name', 'email', 'phone', 'company',
                  'address', 'city', 'country', 'status', 'notes']
        widgets = {
            'client_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. CL-001'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'company': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits = ''.join(c for c in phone if c.isdigit())
        if len(digits) < 7:
            raise forms.ValidationError('Enter a valid phone number (at least 7 digits).')
        return phone
