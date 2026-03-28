from django.db import models
import re


# ================= MAIN ASSET MODEL =================
class Asset(models.Model):
    STATUS_CHOICES = [
        ('good', 'Good'),
        ('damaged', 'Damaged'),
    ]

    CATEGORY_CHOICES = [
        ('available', 'Available'),
        ('damaged', 'Damaged'),
        ('assigned', 'Assigned'),
    ]

    name = models.CharField(max_length=100)
    serial_number = models.CharField(max_length=100, unique=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, blank=True)

    assigned_to = models.CharField(max_length=100, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    assigned_at = models.DateTimeField(blank=True, null=True)

    # ================= SERIAL GENERATION =================
    def generate_serial(self):
        prefix_map = {
            "HP": "LHP",
            "Lenovo": "LLN",
            "Dell": "LDL",
            "Asus": "LAS",
            "Acer": "LAC",
            "Apple": "LAP",
            "Headset": "ET",
            "Mouse": "ET",
            "Keyboard": "ET",
            "Monitor": "ET",
        }

        prefix = prefix_map.get(self.name, "ET")

        last_asset = Asset.objects.filter(
            serial_number__startswith=prefix
        ).order_by('-serial_number').first()

        if last_asset:
            last_number = int(re.findall(r'\d+', last_asset.serial_number)[0])
            new_number = last_number + 1
        else:
            new_number = 1

        return f"{prefix}{new_number:03d}"

    # ================= SAVE LOGIC =================
    def save(self, *args, **kwargs):

        # Auto serial
        if not self.serial_number:
            self.serial_number = self.generate_serial()

        status = self.status.lower() if self.status else ''

        # Status → Category logic
        if status == 'damaged':
            if self.assigned_to:
                self.category = 'assigned'
            else:
                self.category = 'damaged'

        elif status == 'good':
            if self.assigned_to:
                self.category = 'assigned'
            else:
                self.category = 'available'

        # Assign time
        if self.assigned_to and not self.assigned_at:
            from django.utils.timezone import now
            self.assigned_at = now()

        # Reset assign
        if not self.assigned_to:
            self.assigned_at = None

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.serial_number})"


# ================= HISTORY MODEL (NEW FEATURE) =================
class AssetHistory(models.Model):
    ACTION_CHOICES = [
        ('Assigned', 'Assigned'),
        ('Returned', 'Returned'),
    ]

    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)
    employee_name = models.CharField(max_length=100)

    action = models.CharField(max_length=20, choices=ACTION_CHOICES)

    action_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.asset} - {self.action} - {self.employee_name}"