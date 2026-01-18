"""
Django management command to generate dummy leads with realistic data
Usage: python manage.py generate_leads [--count 20]
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random
from faker import Faker
from leads.models import Lead, LeadStatus, LeadSource, LeadPriority
from users.models import User

fake = Faker()


class Command(BaseCommand):
    help = 'Generate dummy leads with realistic data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=20,
            help='Number of leads to generate (default: 20)',
        )

    def handle(self, *args, **options):
        count = options['count']
        
        # Get available users for assignment (optional)
        users = list(User.objects.filter(is_active=True))
        
        # Status distribution weights (more new leads, fewer converted)
        status_weights = {
            LeadStatus.NEW: 0.25,
            LeadStatus.CONTACTED: 0.20,
            LeadStatus.FOLLOW_UP_SCHEDULED: 0.15,
            LeadStatus.QUALIFIED: 0.15,
            LeadStatus.PROPOSAL_SENT: 0.10,
            LeadStatus.CONVERTED: 0.10,
            LeadStatus.LOST: 0.05,
        }
        
        # Source distribution
        sources = [
            LeadSource.WEBSITE_FORM,
            LeadSource.FACEBOOK_ADS,
            LeadSource.INSTAGRAM_ADS,
            LeadSource.FACEBOOK_DM,
            LeadSource.INSTAGRAM_DM,
            LeadSource.MANUAL,
        ]
        
        # Priority distribution
        priorities = [
            LeadPriority.LOW,
            LeadPriority.MEDIUM,
            LeadPriority.HIGH,
        ]
        
        # Company names for more realistic emails
        companies = [
            'techcorp', 'innovate', 'solutions', 'digital', 'global', 'enterprise',
            'systems', 'services', 'group', 'industries', 'ventures', 'partners',
            'consulting', 'marketing', 'media', 'design', 'studio', 'agency'
        ]
        
        # Tags pool
        tags_pool = [
            'interested', 'budget-ready', 'decision-maker', 'follow-up-needed',
            'hot-lead', 'warm-lead', 'cold-lead', 'qualified', 'demo-requested',
            'pricing-requested', 'competitor', 'referral', 'repeat-customer'
        ]
        
        leads_created = 0
        
        for i in range(count):
            # Generate realistic name
            first_name = fake.first_name()
            last_name = fake.last_name()
            full_name = f"{first_name} {last_name}"
            
            # Generate realistic email
            company = random.choice(companies)
            email_domain = random.choice(['com', 'net', 'org', 'io', 'co'])
            email = f"{first_name.lower()}.{last_name.lower()}@{company}.{email_domain}"
            
            # Generate phone number (US format)
            phone = fake.phone_number()
            if len(phone) > 20:
                phone = phone[:20]
            
            # Select status based on weights
            status = random.choices(
                list(status_weights.keys()),
                weights=list(status_weights.values())
            )[0]
            
            # Select source
            source = random.choice(sources)
            
            # Select priority (weighted towards medium)
            priority = random.choices(
                priorities,
                weights=[0.3, 0.5, 0.2]  # low, medium, high
            )[0]
            
            # Random assignment (70% chance of assignment if users exist)
            assigned_to = None
            if users and random.random() < 0.7:
                assigned_to = random.choice(users)
            
            # Generate campaign/ad IDs for social media sources
            campaign_id = None
            ad_id = None
            if source in [LeadSource.FACEBOOK_ADS, LeadSource.INSTAGRAM_ADS]:
                campaign_id = f"camp_{fake.uuid4()[:8]}"
                ad_id = f"ad_{fake.uuid4()[:8]}"
            
            # Generate tags (1-3 random tags)
            num_tags = random.randint(1, 3)
            tags = random.sample(tags_pool, min(num_tags, len(tags_pool)))
            
            # Generate notes (30% chance)
            notes = ""
            if random.random() < 0.3:
                note_templates = [
                    f"Interested in {random.choice(['premium', 'basic', 'enterprise'])} plan",
                    f"Requested demo for {random.choice(['product', 'service', 'platform'])}",
                    f"Budget: ${random.randint(1000, 50000)}",
                    f"Decision maker: {random.choice(['Yes', 'No', 'TBD'])}",
                    f"Follow-up scheduled for next week",
                    f"Referred by {fake.company()}",
                    f"Looking for {random.choice(['immediate', 'Q1', 'Q2', 'Q3', 'Q4'])} implementation",
                ]
                notes = random.choice(note_templates)
            
            # Generate timestamps (spread over last 30 days)
            days_ago = random.randint(0, 30)
            created_at = timezone.now() - timedelta(days=days_ago)
            
            # Set last_contacted_at for contacted leads
            last_contacted_at = None
            if status in [LeadStatus.CONTACTED, LeadStatus.FOLLOW_UP_SCHEDULED, 
                          LeadStatus.QUALIFIED, LeadStatus.PROPOSAL_SENT]:
                contact_days_ago = random.randint(0, days_ago)
                last_contacted_at = timezone.now() - timedelta(days=contact_days_ago)
            
            # Set converted_at for converted leads
            converted_at = None
            if status == LeadStatus.CONVERTED:
                converted_days_ago = random.randint(0, days_ago)
                converted_at = timezone.now() - timedelta(days=converted_days_ago)
            
            # Create the lead
            lead = Lead.objects.create(
                full_name=full_name,
                email=email,
                phone=phone,
                source=source,
                campaign_id=campaign_id,
                ad_id=ad_id,
                status=status,
                priority=priority,
                assigned_to=assigned_to,
                tags=tags,
                notes=notes,
            )
            
            # Override created_at if needed
            if days_ago > 0:
                Lead.objects.filter(id=lead.id).update(created_at=created_at)
                lead.refresh_from_db()
            
            # Set last_contacted_at if applicable
            if last_contacted_at:
                Lead.objects.filter(id=lead.id).update(last_contacted_at=last_contacted_at)
            
            # Set converted_at if applicable
            if converted_at:
                Lead.objects.filter(id=lead.id).update(converted_at=converted_at)
            
            leads_created += 1
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Created lead {leads_created}/{count}: {full_name} ({email}) - {status}'
                )
            )
        
        # Summary
        status_counts = {}
        for status_value, _ in LeadStatus.choices:
            count = Lead.objects.filter(status=status_value, is_deleted=False).count()
            status_counts[status_value] = count
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully created {leads_created} leads!\n'))
        self.stdout.write('Status distribution:')
        for status_value, status_label in LeadStatus.choices:
            count = status_counts.get(status_value, 0)
            self.stdout.write(f'  {status_label}: {count}')

