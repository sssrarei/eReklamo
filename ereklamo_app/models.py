from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from django.db.models.signals import post_save
from django.dispatch import receiver


class Personnel(models.Model):
    """
    PERSONNEL table for admins & barangay staff.
    Separate from ordinary resident users.
    """
    ROLE_ADMIN = "Admin"
    ROLE_STAFF = "Barangay Staff"

    ROLE_CHOICES = [
        (ROLE_ADMIN, "Admin"),
        (ROLE_STAFF, "Barangay Staff"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="personnel", null=True, blank=True)
    full_name = models.CharField(max_length=255, blank=True)
    role = models.CharField(max_length=30, choices=ROLE_CHOICES)
    is_active_now = models.BooleanField(default=False) 
    last_active = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Personnel"
        ordering = ["-last_active", "full_name"]

    def __str__(self):
        return f"{self.full_name or self.user.username} ({self.role})"

    def active_status_display(self):
        """
        Human-friendly active status string for UI:
        - "Active now"
        - "1h ago", "2d ago", etc.
        - "Offline"
        """
        if self.is_active_now:
            return "Active now"

        if not self.last_active:
            return "Offline"

        diff = timezone.now() - self.last_active
        seconds = diff.total_seconds()
        minutes = int(seconds // 60)
        hours = int(minutes // 60)
        days = diff.days

        if minutes < 1:
            return "Active now"
        if minutes < 60:
            return f"{minutes}m ago"
        if hours < 24:
            return f"{hours}h ago"
        return f"{days}d ago"





class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:140]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Complaint(models.Model):
    STATUS_PENDING = "Pending"
    STATUS_IN_PROGRESS = "In Progress"
    STATUS_RESOLVED = "Resolved"
    STATUS_REJECTED = "Rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_RESOLVED, "Resolved"),
        (STATUS_REJECTED, "Rejected"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="complaints")
  
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="complaints")
    title = models.CharField(max_length=255)
    description = models.TextField()
    photo = models.ImageField(upload_to="complaints/", blank=True, null=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=STATUS_PENDING)
    remarks = models.TextField(blank=True, null=True)
    date_submitted = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_submitted"]

    def __str__(self):
        return f"{self.title} — {self.user.username}"


class ComplaintStatusHistory(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name="status_history")
    previous_status = models.CharField(max_length=30, blank=True, null=True)
    new_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="status_changes")
    remarks = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        who = self.changed_by.username if self.changed_by else "System"
        return f"{self.complaint.id}: {self.previous_status} → {self.new_status} at {self.timestamp} by {who}"


class Suggestion(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="suggestions")
    suggestion = models.TextField()
    date_submitted = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_submitted"]

    def __str__(self):
        return f"Suggestion by {self.user.username} @ {self.date_submitted:%Y-%m-%d %H:%M}"


from django.contrib.auth.models import User

@receiver(post_save, sender=User)
def create_personnel_for_superuser(sender, instance, created, **kwargs):
    if created and instance.is_superuser:
        Personnel.objects.create(
            user=instance,
            full_name=instance.username,
            role=Personnel.ROLE_ADMIN
        )