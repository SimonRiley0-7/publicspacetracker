# analytics/models.py
from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from spaces.models import PublicSpace

class Report(models.Model):
    REPORT_TYPES = (
        ('daily', 'Daily Report'),
        ('weekly', 'Weekly Report'),
        ('monthly', 'Monthly Report'),
        ('quarterly', 'Quarterly Report'),
        ('annual', 'Annual Report'),
        ('custom', 'Custom Report'),
    )
    
    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    date_from = models.DateField()
    date_to = models.DateField()
    spaces = models.ManyToManyField(PublicSpace, related_name='reports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    file = models.FileField(upload_to='reports/', null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"{self.title} ({self.get_report_type_display()})"

    def get_absolute_url(self):
        return reverse('report-detail', kwargs={'pk': self.pk})

class SustainabilityMetric(models.Model):
    space = models.ForeignKey(PublicSpace, on_delete=models.CASCADE, related_name='sustainability_metrics')
    date = models.DateField()
    energy_saved = models.DecimalField(max_digits=10, decimal_places=2, help_text="kWh", null=True, blank=True)
    water_saved = models.DecimalField(max_digits=10, decimal_places=2, help_text="liters", null=True, blank=True)
    carbon_footprint_reduced = models.DecimalField(max_digits=10, decimal_places=2, help_text="kg CO2", null=True, blank=True)
    waste_reduced = models.DecimalField(max_digits=10, decimal_places=2, help_text="kg", null=True, blank=True)
    
    def __str__(self):
        return f"{self.space.name} Metrics - {self.date}"
    
    class Meta:
        unique_together = ('space', 'date')