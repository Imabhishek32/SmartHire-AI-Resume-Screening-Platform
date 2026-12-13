from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator
from django.db import models

EDUCATION = [(0, "Not required"), (1, "Diploma"), (2, "Bachelor's"), (3, "Master's"), (4, "PhD")]
STAGES = [(s, s) for s in ("Applied", "Under Review", "Shortlisted", "Interview Scheduled", "Interview Completed", "Selected", "Rejected")]

class Job(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    location = models.CharField(max_length=120)
    description = models.TextField()
    required_skills = models.CharField(max_length=500, help_text="Comma separated")
    optional_skills = models.CharField(max_length=500, blank=True, help_text="Comma separated")
    min_experience = models.PositiveIntegerField(default=0, validators=[MaxValueValidator(50)])
    education = models.IntegerField(choices=EDUCATION, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Application(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    file_hash = models.CharField(max_length=64)
    text = models.TextField()
    score = models.FloatField()
    breakdown = models.JSONField()
    status = models.CharField(max_length=30, choices=STAGES, default="Applied")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-score"]
        constraints = [models.UniqueConstraint(fields=["job", "file_hash"], name="unique_resume_per_job")]
