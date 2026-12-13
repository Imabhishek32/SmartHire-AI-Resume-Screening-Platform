import hashlib
from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from . import services
from .models import STAGES, Application, Job

class RegisterForm(UserCreationForm):
    email = forms.EmailField()
    class Meta:
        model = User
        fields = ["username", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email already has an account.")
        return email

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        exclude = ["owner"]

class ReviewForm(forms.ModelForm):
    email_candidate = forms.BooleanField(required=False, label="Email the candidate this status")
    class Meta:
        model = Application
        fields = ["status", "notes"]

def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return render(request, "form.html", {"form": form, "title": "Create recruiter account"})

@login_required
def dashboard(request):
    q = request.GET.get("q", "")
    jobs = Job.objects.filter(owner=request.user, title__icontains=q).annotate(total=Count("applications")).order_by("-created_at")
    apps = Application.objects.filter(job__owner=request.user)
    stats = [("Jobs", Job.objects.filter(owner=request.user).count()), ("Candidates", apps.count()),
             ("Awaiting review", apps.filter(status__in=["Applied", "Under Review"]).count()), ("Shortlisted", apps.filter(status="Shortlisted").count())]
    return render(request, "dashboard.html", {"jobs": jobs, "stats": stats, "q": q})

@login_required
def job_form(request, pk=None):
    job = get_object_or_404(Job, pk=pk, owner=request.user) if pk else Job(owner=request.user)
    form = JobForm(request.POST or None, instance=job)
    if form.is_valid():
        form.save()
        for a in job.applications.all():
            a.score, a.breakdown = services.match(job, a.text)
            a.save()
        messages.success(request, "Job saved.")
        return redirect("job", job.pk)
    return render(request, "form.html", {"form": form, "title": "Edit job" if pk else "New job"})

@login_required
@require_POST
def job_delete(request, pk):
    get_object_or_404(Job, pk=pk, owner=request.user).delete()
    messages.success(request, "Job deleted.")
    return redirect("dashboard")

@login_required
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk, owner=request.user)
    if request.method == "POST":
        files = request.FILES.getlist("resumes")
        if not files:
            messages.error(request, "Choose at least one file.")
        for f in files[:10]:
            try:
                if f.size > 5 * 1024 * 1024:
                    raise ValueError("Larger than 5 MB.")
                data = f.read()
                digest = hashlib.sha256(data).hexdigest()
                if job.applications.filter(file_hash=digest).exists():
                    raise ValueError("Already uploaded for this job.")
                text = services.extract_text(f.name, data)
                score, breakdown = services.match(job, text)
                info = services.contact(text)
                Application.objects.create(job=job, file_hash=digest, text=text, score=score, breakdown=breakdown,
                    name=info["name"][:120], email=info["email"][:254], phone=info["phone"][:30])
                messages.success(request, f"{f.name}: added.")
            except ValueError as e:
                messages.error(request, f"{f.name}: {e}")
            except Exception:
                messages.error(request, f"{f.name}: could not be read.")
        if len(files) > 10:
            messages.error(request, "Only the first 10 files were processed.")
        return redirect("job", pk)
    status = request.GET.get("status", "")
    apps = job.applications.filter(status=status) if status else job.applications.all()
    return render(request, "job.html", {"job": job, "apps": apps, "status": status, "stages": STAGES})

@login_required
def candidate(request, pk):
    app = get_object_or_404(Application, pk=pk, job__owner=request.user)
    form = ReviewForm(request.POST or None, instance=app)
    if form.is_valid():
        form.save()
        messages.success(request, "Review saved.")
        if form.cleaned_data["email_candidate"]:
            try:
                if not app.email:
                    raise ValueError
                send_mail(f"Your application: {app.job.title}", f"Your application status is now: {app.status}", None, [app.email])
                messages.success(request, "Email sent.")
            except Exception:
                messages.error(request, "Email not sent. Check the address and email settings.")
        return redirect("candidate", pk)
    return render(request, "candidate.html", {"app": app, "form": form})
