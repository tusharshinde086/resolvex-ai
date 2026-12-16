from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.text import slugify

from apps.businesses.models import Business, Membership, Department
from apps.customers.models import Customer


class Command(BaseCommand):
    help = "Insert realistic ResolveX AI demo data"

    def handle(self, *args, **options):
        User = get_user_model()

        # Use the existing administrator
        admin = User.objects.filter(email="admin@gmail.com").first()

        if not admin:
            self.stdout.write(
                self.style.ERROR(
                    "Admin not found. Run python manage.py createsuperuser first."
                )
            )
            return

        business_data = [
            ("TechNova Electronics", "Retail"),
            ("HealthFirst Clinic", "Healthcare"),
            ("Bright Future Academy", "Education"),
            ("SecureBank Finance", "Banking & Finance"),
            ("Spice Garden Restaurant", "Restaurant & Food"),
            ("TravelEase Holidays", "Travel & Hospitality"),
            ("CloudWorks Solutions", "IT & Software"),
        ]

        departments = [
            ("Customer Support", "General customer queries"),
            ("Technical Support", "Technical issues and troubleshooting"),
            ("Billing", "Payments, refunds and invoices"),
            ("Sales", "Product and service enquiries"),
        ]

        customer_names = [
            ("Aarav Sharma", "aarav"),
            ("Priya Patel", "priya"),
            ("Rahul Verma", "rahul"),
            ("Sneha Joshi", "sneha"),
            ("Rohan Mehta", "rohan"),
            ("Ananya Desai", "ananya"),
            ("Karan Shah", "karan"),
            ("Neha Kulkarni", "neha"),
            ("Aditya Singh", "aditya"),
            ("Pooja Gupta", "pooja"),
        ]

        total_customers = 0
        total_departments = 0
        total_agents = 0

        for business_name, business_type in business_data:
            slug = slugify(business_name)

            business, created = Business.objects.get_or_create(
                name=business_name,
                defaults={
                    "business_type": business_type,
                    "support_email": f"support@{slug}.example.com",
                    "timezone": "Asia/Kolkata",
                    "is_active": True,
                },
            )

            if created:
                self.stdout.write(f"Created business: {business.name}")

            # Assign existing administrator as business owner
            Membership.objects.get_or_create(
                user=admin,
                business=business,
                defaults={
                    "role": Membership.Role.OWNER,
                    "is_active": True,
                },
            )

            # Create departments
            for department_name, description in departments:
                _, department_created = Department.objects.get_or_create(
                    business=business,
                    name=department_name,
                    defaults={
                        "description": description,
                        "is_active": True,
                    },
                )
                if department_created:
                    total_departments += 1

            # Create a demo support agent
            agent_email = f"agent@{slug}.example.com"

            agent, agent_created = User.objects.get_or_create(
                email=agent_email,
                defaults={
                    "first_name": "Demo",
                    "last_name": "Agent",
                    "is_active": True,
                },
            )

            if agent_created:
                agent.set_password("Demo@12345")
                agent.save()
                total_agents += 1

            Membership.objects.get_or_create(
                user=agent,
                business=business,
                defaults={
                    "role": Membership.Role.AGENT,
                    "is_active": True,
                },
            )

            # Create sample customers
            for customer_name, username in customer_names:
                email = f"{username}@example.com"

                _, customer_created = Customer.objects.get_or_create(
                    business=business,
                    email=email,
                    defaults={
                        "name": customer_name,
                        "phone": "",
                        "source": "Website",
                    },
                )

                if customer_created:
                    total_customers += 1

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            "ResolveX AI demo data inserted successfully!"
        ))
        self.stdout.write(f"Businesses: {Business.objects.count()}")
        self.stdout.write(f"Departments created: {total_departments}")
        self.stdout.write(f"Agents created: {total_agents}")
        self.stdout.write(f"Customers created: {total_customers}")
        self.stdout.write(
            "Demo agent password for newly created accounts: Demo@12345"
        )
