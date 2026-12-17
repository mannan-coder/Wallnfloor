from django.db import migrations, models
from django.core.validators import MinValueValidator, MaxValueValidator

class Migration(migrations.Migration):
    dependencies = [("core","0001_initial")]
    operations = [
        migrations.CreateModel(name="DirectCampaign", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("advertiser",models.CharField(max_length=140)),
            ("headline",models.CharField(max_length=140)),
            ("description",models.CharField(max_length=300)),
            ("destination",models.URLField(max_length=500)),
            ("category",models.CharField(max_length=24,choices=[(x,x.replace("_"," ").title()) for x in ("home_improvement","furniture","lighting","interior_services","other")])),
            ("status",models.CharField(max_length=16,choices=[("draft","Draft"),("approved","Approved"),("paused","Paused")],default="draft")),
            ("family_safe_reviewed",models.BooleanField(default=False)),
            ("rights_confirmed",models.BooleanField(default=False)),
            ("enabled",models.BooleanField(default=False)),
            ("blog",models.BooleanField(default=True)),
            ("calculator",models.BooleanField(default=True)),
            ("mobile",models.BooleanField(default=True)),
            ("desktop",models.BooleanField(default=True)),
            ("starts_at",models.DateTimeField()),
            ("ends_at",models.DateTimeField()),
            ("priority",models.PositiveSmallIntegerField(default=0,validators=[MaxValueValidator(100)],help_text="Manual placement priority, not an auction bid.")),
            ("monthly_fee_pkr",models.DecimalField(max_digits=12,decimal_places=2,default=0,validators=[MinValueValidator(0)],help_text="Contracted monthly sponsorship amount, not measured earnings.")),
            ("review_note",models.TextField(blank=True,help_text="Record creative, destination and advertiser review.")),
            ("updated_at",models.DateTimeField(auto_now=True)),
        ]),
    ]
