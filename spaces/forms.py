# spaces/forms.py (update to include UtilizationRecordForm)

from django import forms
from .models import PublicSpace, SpaceCategory, UtilizationRecord
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Div, Field
from django.core.exceptions import ValidationError

class PublicSpaceForm(forms.ModelForm):
    AMENITIES_CHOICES = (
        ('wifi', 'Wi-Fi'),
        ('parking', 'Parking'),
        ('restrooms', 'Restrooms'),
        ('seating', 'Seating'),
        ('lighting', 'Lighting'),
        ('water_fountain', 'Water Fountain'),
        ('bike_racks', 'Bike Racks'),
        ('play_area', 'Play Area'),
        ('green_space', 'Green Space'),
        ('recycling_bins', 'Recycling Bins'),
    )

    SUSTAINABILITY_FEATURES = (
        ('solar_panels', 'Solar Panels'),
        ('rainwater_harvesting', 'Rainwater Harvesting'),
        ('green_roof', 'Green Roof'),
        ('energy_efficient_lighting', 'Energy-Efficient Lighting'),
        ('native_plants', 'Native Plant Landscaping'),
    )

    ACCESSIBILITY_FEATURES = (
        ('wheelchair_access', 'Wheelchair Access'),
        ('braille_signage', 'Braille Signage'),
        ('hearing_loop', 'Hearing Loop'),
        ('accessible_restrooms', 'Accessible Restrooms'),
        ('elevators', 'Elevators'),
    )

    amenities = forms.MultipleChoiceField(
        choices=AMENITIES_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    sustainability_features = forms.MultipleChoiceField(
        choices=SUSTAINABILITY_FEATURES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    accessibility_features = forms.MultipleChoiceField(
        choices=ACCESSIBILITY_FEATURES,
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    opening_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=False
    )
    closing_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=False
    )

    class Meta:
        model = PublicSpace
        fields = [
            'name', 'category', 'address', 'latitude', 'longitude',
            'area_size', 'max_capacity', 'description', 'amenities',
            'sustainability_features', 'accessibility_features',
            'opening_time', 'closing_time', 'image'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'latitude': forms.NumberInput(attrs={'step': '0.000001'}),
            'longitude': forms.NumberInput(attrs={'step': '0.000001'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='form-group col-md-6 mb-0'),
                Column('category', css_class='form-group col-md-6 mb-0'),
            ),
            Row(
                Column('address', css_class='form-group col-md-8 mb-0'),
                Column(
                    Field('latitude', css_class='form-control-sm'),
                    Field('longitude', css_class='form-control-sm'),
                    css_class='form-group col-md-4 mb-0'
                ),
            ),
            Row(
                Column('area_size', css_class='form-group col-md-4 mb-0'),
                Column('max_capacity', css_class='form-group col-md-4 mb-0'),
                Column(
                    Field('opening_time', css_class='form-control-sm'),
                    Field('closing_time', css_class='form-control-sm'),
                    css_class='form-group col-md-4 mb-0'
                ),
            ),
            'description',
            Div(
                Field('amenities', css_class='mb-3'),
                css_class='border p-3 rounded mb-3 bg-light'
            ),
            Div(
                Field('sustainability_features', css_class='mb-3'),
                css_class='border p-3 rounded mb-3 bg-light'
            ),
            Div(
                Field('accessibility_features', css_class='mb-3'),
                css_class='border p-3 rounded mb-3 bg-light'
            ),
            'image',
            Submit('submit', 'Save Space', css_class='btn btn-success mt-3')
        )

    def clean(self):
        cleaned_data = super().clean()
        area_size = cleaned_data.get('area_size')
        max_capacity = cleaned_data.get('max_capacity')
        latitude = cleaned_data.get('latitude')
        longitude = cleaned_data.get('longitude')
        opening_time = cleaned_data.get('opening_time')
        closing_time = cleaned_data.get('closing_time')

        if area_size and area_size <= 0:
            raise ValidationError("Area size must be positive.")
        if max_capacity and max_capacity <= 0:
            raise ValidationError("Maximum capacity must be positive.")
        if latitude and (latitude < -90 or latitude > 90):
            raise ValidationError("Latitude must be between -90 and 90 degrees.")
        if longitude and (longitude < -180 or longitude > 180):
            raise ValidationError("Longitude must be between -180 and 180 degrees.")
        if opening_time and closing_time and opening_time >= closing_time:
            raise ValidationError("Closing time must be after opening time.")

        return cleaned_data

class SpaceCategoryForm(forms.ModelForm):
    class Meta:
        model = SpaceCategory
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            'name',
            'description',
            Submit('submit', 'Create Category', css_class='btn btn-primary')
        )

class UtilizationRecordForm(forms.ModelForm):
    WEATHER_CONDITIONS = (
        ('', 'Select Weather'),
        ('sunny', 'Sunny'),
        ('cloudy', 'Cloudy'),
        ('rainy', 'Rainy'),
        ('snowy', 'Snowy'),
        ('windy', 'Windy'),
    )

    weather_condition = forms.ChoiceField(
        choices=WEATHER_CONDITIONS,
        required=False
    )

    class Meta:
        model = UtilizationRecord
        fields = [
            'occupancy_count', 'utilization_percentage',
            'weather_condition', 'temperature', 'notes'
        ]
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
            'temperature': forms.NumberInput(attrs={'step': '0.1'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('occupancy_count', css_class='form-group col-md-6 mb-0'),
                Column('utilization_percentage', css_class='form-group col-md-6 mb-0'),
            ),
            Row(
                Column('weather_condition', css_class='form-group col-md-6 mb-0'),
                Column('temperature', css_class='form-group col-md-6 mb-0'),
            ),
            'notes',
            Submit('submit', 'Add Record', css_class='btn btn-success mt-3')
        )

    def clean(self):
        cleaned_data = super().clean()
        occupancy_count = cleaned_data.get('occupancy_count')
        utilization_percentage = cleaned_data.get('utilization_percentage')
        temperature = cleaned_data.get('temperature')

        if occupancy_count is not None and occupancy_count < 0:
            raise ValidationError("Occupancy count cannot be negative.")
        if utilization_percentage is not None:
            if utilization_percentage < 0 or utilization_percentage > 100:
                raise ValidationError("Utilization percentage must be between 0 and 100.")
        if temperature is not None and (temperature < -50 or temperature > 60):
            raise ValidationError("Temperature must be between -50°C and 60°C.")

        return cleaned_data