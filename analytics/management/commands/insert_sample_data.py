from django.core.management.base import BaseCommand
from django.utils import timezone
from spaces.models import PublicSpace, UtilizationRecord, SpaceCategory
from analytics.models import Report, SustainabilityMetric
from core.models import UserProfile
from django.contrib.auth.models import User
from django.db.models import Avg
import random
from datetime import timedelta
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

class Command(BaseCommand):
    help = 'Inserts sample data into the PublicSpaceTracker database'

    def handle(self, *args, **options):
        try:
            # Create a sample user (e.g., admin) if not exists
            user, created = User.objects.get_or_create(
                username='admin',
                defaults={'password': 'admin123', 'is_staff': True, 'is_superuser': True}
            )
            if created:
                user.set_password('admin123')
                user.save()
                # Create UserProfile for admin
                UserProfile.objects.get_or_create(user=user, defaults={'role': 'admin'})
                self.stdout.write(self.style.SUCCESS('Successfully created admin user and profile'))

            # Create a sample SpaceCategory
            category, created = SpaceCategory.objects.get_or_create(
                name='Public Spaces',
                defaults={'description': 'General category for public spaces'}
            )
            if created:
                self.stdout.write(self.style.SUCCESS('Successfully created SpaceCategory'))

            # Sample Public Spaces with amenities, sustainability, and accessibility features
            spaces_data = [
                {
                    'name': 'Central Park',
                    'category': category,
                    'address': 'New York, NY',
                    'latitude': 40.7829,
                    'longitude': -73.9654,
                    'area_size': 340.0,
                    'max_capacity': 5000,
                    'description': 'A large urban park in Manhattan.',
                    'amenities': ['wifi', 'restrooms', 'seating', 'green_space', 'recycling_bins'],
                    'sustainability_features': ['solar_panels', 'native_plants', 'rainwater_harvesting'],
                    'accessibility_features': ['wheelchair_access', 'accessible_restrooms', 'braille_signage'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('06:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('23:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'City Library',
                    'category': category,
                    'address': 'Boston, MA',
                    'latitude': 42.3601,
                    'longitude': -71.0589,
                    'area_size': 50.0,
                    'max_capacity': 300,
                    'description': 'A public library with extensive resources.',
                    'amenities': ['wifi', 'seating', 'lighting'],
                    'sustainability_features': ['energy_efficient_lighting', 'green_roof'],
                    'accessibility_features': ['wheelchair_access', 'hearing_loop', 'elevators'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('09:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('17:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Community Gym',
                    'category': category,
                    'address': 'Chicago, IL',
                    'latitude': 41.8781,
                    'longitude': -87.6298,
                    'area_size': 20.0,
                    'max_capacity': 150,
                    'description': 'A local fitness center.',
                    'amenities': ['parking', 'restrooms', 'water_fountain'],
                    'sustainability_features': ['energy_efficient_lighting'],
                    'accessibility_features': ['wheelchair_access', 'accessible_restrooms'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('06:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('22:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Riverside Plaza',
                    'category': category,
                    'address': 'Seattle, WA',
                    'latitude': 47.6062,
                    'longitude': -122.3321,
                    'area_size': 150.0,
                    'max_capacity': 1000,
                    'description': 'A scenic plaza by the river.',
                    'amenities': ['seating', 'lighting', 'bike_racks'],
                    'sustainability_features': ['native_plants', 'rainwater_harvesting'],
                    'accessibility_features': ['wheelchair_access', 'braille_signage'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('08:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('20:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Downtown Arena',
                    'category': category,
                    'address': 'Los Angeles, CA',
                    'latitude': 34.0522,
                    'longitude': -118.2437,
                    'area_size': 200.0,
                    'max_capacity': 2000,
                    'description': 'A large event arena.',
                    'amenities': ['parking', 'restrooms', 'seating'],
                    'sustainability_features': ['solar_panels', 'green_roof'],
                    'accessibility_features': ['wheelchair_access', 'elevators'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('10:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('00:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Greenfield Park',
                    'category': category,
                    'address': 'Denver, CO',
                    'latitude': 39.7392,
                    'longitude': -104.9903,
                    'area_size': 100.0,
                    'max_capacity': 800,
                    'description': 'A green park in the city.',
                    'amenities': ['play_area', 'green_space', 'bike_racks'],
                    'sustainability_features': ['native_plants', 'rainwater_harvesting'],
                    'accessibility_features': ['wheelchair_access', 'accessible_restrooms'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('07:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('21:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Urban Library',
                    'category': category,
                    'address': 'San Francisco, CA',
                    'latitude': 37.7749,
                    'longitude': -122.4194,
                    'area_size': 40.0,
                    'max_capacity': 250,
                    'description': 'A modern urban library.',
                    'amenities': ['wifi', 'seating', 'lighting'],
                    'sustainability_features': ['energy_efficient_lighting', 'green_roof'],
                    'accessibility_features': ['wheelchair_access', 'hearing_loop'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('09:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('18:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Fitness Center',
                    'category': category,
                    'address': 'Austin, TX',
                    'latitude': 30.2672,
                    'longitude': -97.7431,
                    'area_size': 15.0,
                    'max_capacity': 120,
                    'description': 'A small fitness facility.',
                    'amenities': ['parking', 'water_fountain'],
                    'sustainability_features': ['energy_efficient_lighting'],
                    'accessibility_features': ['wheelchair_access'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('06:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('22:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Harbor Square',
                    'category': category,
                    'address': 'Portland, OR',
                    'latitude': 45.5231,
                    'longitude': -122.6765,
                    'area_size': 80.0,
                    'max_capacity': 600,
                    'description': 'A square near the harbor.',
                    'amenities': ['seating', 'bike_racks', 'lighting'],
                    'sustainability_features': ['solar_panels', 'native_plants'],
                    'accessibility_features': ['wheelchair_access', 'braille_signage'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('08:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('20:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Mountain Park',
                    'category': category,
                    'address': 'Salt Lake City, UT',
                    'latitude': 40.7608,
                    'longitude': -111.8910,
                    'area_size': 90.0,
                    'max_capacity': 400,
                    'description': 'A park with mountain views.',
                    'amenities': ['play_area', 'green_space'],
                    'sustainability_features': ['native_plants', 'rainwater_harvesting'],
                    'accessibility_features': ['wheelchair_access'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('07:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('21:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Cultural Hall',
                    'category': category,
                    'address': 'Phoenix, AZ',
                    'latitude': 33.4484,
                    'longitude': -112.0740,
                    'area_size': 30.0,
                    'max_capacity': 350,
                    'description': 'A venue for cultural events.',
                    'amenities': ['seating', 'lighting'],
                    'sustainability_features': ['solar_panels', 'energy_efficient_lighting'],
                    'accessibility_features': ['wheelchair_access', 'elevators'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('10:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('22:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Lakeside Pavilion',
                    'category': category,
                    'address': 'Minneapolis, MN',
                    'latitude': 44.9778,
                    'longitude': -93.2650,
                    'area_size': 60.0,
                    'max_capacity': 450,
                    'description': 'A pavilion by the lake.',
                    'amenities': ['seating', 'green_space', 'bike_racks'],
                    'sustainability_features': ['green_roof', 'native_plants'],
                    'accessibility_features': ['wheelchair_access', 'accessible_restrooms'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('08:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('20:00', '%H:%M')),
                    'created_by': user
                },
                {
                    'name': 'Tech Hub',
                    'category': category,
                    'address': 'San Diego, CA',
                    'latitude': 32.7157,
                    'longitude': -117.1611,
                    'area_size': 25.0,
                    'max_capacity': 200,
                    'description': 'A tech community space.',
                    'amenities': ['wifi', 'seating', 'lighting'],
                    'sustainability_features': ['energy_efficient_lighting'],
                    'accessibility_features': ['wheelchair_access', 'hearing_loop'],
                    'opening_time': timezone.make_aware(timezone.datetime.strptime('09:00', '%H:%M')),
                    'closing_time': timezone.make_aware(timezone.datetime.strptime('18:00', '%H:%M')),
                    'created_by': user
                },
            ]

            # Create Public Spaces
            spaces = []
            for data in spaces_data:
                space, created = PublicSpace.objects.get_or_create(
                    name=data['name'],
                    defaults={
                        'category': data['category'],
                        'address': data['address'],
                        'latitude': data['latitude'],
                        'longitude': data['longitude'],
                        'area_size': data['area_size'],
                        'max_capacity': data['max_capacity'],
                        'description': data['description'],
                        'amenities': data['amenities'],
                        'sustainability_features': data['sustainability_features'],
                        'accessibility_features': data['accessibility_features'],
                        'opening_time': data['opening_time'],
                        'closing_time': data['closing_time'],
                        'created_by': data['created_by']
                    }
                )
                spaces.append(space)
                if created:
                    self.stdout.write(self.style.SUCCESS(f'Successfully created space: {space.name}'))
                else:
                    self.stdout.write(f'Space {space.name} already exists')

            # Generate Bulk Utilization Records
            weather_conditions = ['sunny', 'cloudy', 'rainy', 'snowy', 'windy']  # From UtilizationRecordForm
            for space in spaces:
                for _ in range(random.randint(50, 100)):  # 50-100 records per space
                    days_ago = random.randint(0, 30)
                    hour = random.randint(0, 23)
                    timestamp = timezone.now() - timedelta(days=days_ago, hours=hour)
                    occupancy = random.randint(0, int(space.max_capacity * 1.5))
                    utilization = min(100, (occupancy / space.max_capacity) * 100)
                    UtilizationRecord.objects.create(
                        space=space,
                        timestamp=timestamp,
                        occupancy_count=occupancy,
                        utilization_percentage=utilization,
                        weather_condition=random.choice(weather_conditions),
                        temperature=random.uniform(10.0, 35.0),
                        recorded_by=user
                    )
                self.stdout.write(self.style.SUCCESS(f'Created utilization records for {space.name}'))

            # Create Sample Sustainability Metrics
            for space in spaces[:5]:  # For the first 5 spaces
                SustainabilityMetric.objects.create(
                    space=space,
                    date=timezone.now().date() - timedelta(days=random.randint(0, 30)),
                    energy_saved=random.uniform(100.0, 1000.0),
                    water_saved=random.uniform(500.0, 5000.0),
                    carbon_footprint_reduced=random.uniform(50.0, 500.0),
                    waste_reduced=random.uniform(10.0, 100.0)
                )
                self.stdout.write(self.style.SUCCESS(f'Created sustainability metrics for {space.name}'))

            # Create Sample Reports
            reports_data = [
                {
                    'title': 'Monthly Utilization - April 2025',
                    'report_type': 'monthly',
                    'date_from': timezone.now().date() - timedelta(days=30),
                    'date_to': timezone.now().date(),
                    'spaces': [spaces[0], spaces[1], spaces[2]],  # Central Park, City Library, Community Gym
                    'created_by': user
                },
                {
                    'title': 'Weekly Park Usage - Week 1',
                    'report_type': 'weekly',
                    'date_from': timezone.now().date() - timedelta(days=7),
                    'date_to': timezone.now().date(),
                    'spaces': [spaces[0], spaces[5]],  # Central Park, Greenfield Park
                    'created_by': user
                },
                {
                    'title': 'Gym Utilization Report',
                    'report_type': 'daily',
                    'date_from': timezone.now().date(),
                    'date_to': timezone.now().date(),
                    'spaces': [spaces[2], spaces[7]],  # Community Gym, Fitness Center
                    'created_by': user
                },
                {
                    'title': 'Quarterly Urban Spaces Review',
                    'report_type': 'quarterly',
                    'date_from': timezone.now().date() - timedelta(days=90),
                    'date_to': timezone.now().date(),
                    'spaces': [spaces[3], spaces[4], spaces[8]],  # Riverside Plaza, Downtown Arena, Harbor Square
                    'created_by': user
                },
                {
                    'title': 'Custom Event Space Analysis',
                    'report_type': 'custom',
                    'date_from': timezone.now().date() - timedelta(days=15),
                    'date_to': timezone.now().date() - timedelta(days=5),
                    'spaces': [spaces[9], spaces[10], spaces[11]],  # Mountain Park, Cultural Hall, Lakeside Pavilion
                    'created_by': user
                },
            ]

            # Create Reports and Generate PDFs
            for report_data in reports_data:
                report = Report.objects.create(
                    title=report_data['title'],
                    report_type=report_data['report_type'],
                    date_from=report_data['date_from'],
                    date_to=report_data['date_to'],
                    created_by=report_data['created_by']
                )
                report.spaces.set(report_data['spaces'])
                buffer = BytesIO()
                p = canvas.Canvas(buffer, pagesize=letter)
                p.setFont("Helvetica", 12)
                p.drawString(100, 750, f"Report: {report.title}")
                p.drawString(100, 730, f"Type: {report.get_report_type_display()}")
                p.drawString(100, 710, f"Period: {report.date_from} to {report.date_to}")
                y = 680
                for space in report.spaces.all():
                    avg_utilization = UtilizationRecord.objects.filter(
                        space=space,
                        timestamp__date__gte=report.date_from,
                        timestamp__date__lte=report.date_to
                    ).aggregate(avg=Avg('utilization_percentage'))['avg'] or 0
                    p.drawString(100, y, f"{space.name}: {avg_utilization:.1f}% utilization")
                    y -= 20
                    if y < 50:
                        p.showPage()
                        y = 750
                p.showPage()
                p.save()
                buffer.seek(0)
                report.file.save(f"{report.title}.pdf", buffer)
                report.save()
                self.stdout.write(self.style.SUCCESS(f'Created report: {report.title}'))

            self.stdout.write(self.style.SUCCESS('Sample data inserted successfully!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error inserting data: {str(e)}'))