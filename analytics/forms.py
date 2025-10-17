# analytics/forms.py
from django import forms
from .models import Report

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['title', 'report_type', 'date_from', 'date_to', 'spaces']
        widgets = {
            'date_from': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'date_to': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Enter report title'})
        self.fields['report_type'].widget.attrs.update({'class': 'form-control'})
        self.fields['spaces'].widget.attrs.update({'class': 'form-control', 'multiple': True})
        if 'spaces' in self.fields:
            self.fields['spaces'].queryset = self.fields['spaces'].queryset.order_by('name')
        for field_name, field in self.fields.items():
            field.label_suffix = ""

    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get('date_from')
        date_to = cleaned_data.get('date_to')

        if date_from and date_to and date_from > date_to:
            raise forms.ValidationError("The 'Date From' must be earlier than or equal to 'Date To'.")
        
        return cleaned_data