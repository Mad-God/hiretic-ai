from django.conf import settings
from django.db import models


class JobPortal(models.Model):
    name = models.CharField(max_length=255, unique=True)
    integration_done = models.BooleanField(default=False)
    integration_code = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name


class JobOpening(models.Model):
    portal = models.ForeignKey(JobPortal, on_delete=models.CASCADE, related_name='openings')
    opening_link = models.URLField()
    discovered_date = models.DateTimeField()
    job_description = models.TextField()
    years_of_experience = models.FloatField()
    opening_start_date = models.DateTimeField()
    opening_end_date = models.DateTimeField(null=True, blank=True)
    target_position = models.CharField(max_length=255)
    location = models.CharField(max_length=255, blank=True)
    company = models.CharField(max_length=255)
    company_headcount = models.IntegerField()

    def __str__(self) -> str:
        return f"{self.company} - {self.target_position}"


class ResumeFormat(models.TextChoices):
        PDF = 'pdf', 'PDF'
        IMAGE = 'image', 'Image'
        TXT = 'txt', 'Text'
        DOC = 'doc', "Doc"

class ParseStatus(models.TextChoices):
    IN_PROGRESS = 'in_progress', 'In Progress'
    COMPLETE = 'complete', 'Complete'
    FAILED = 'failed', 'Failed'



class Resume(models.Model):
    class ResumeFormat(models.TextChoices):
        PDF = 'pdf', 'PDF'
        IMAGE = 'image', 'Image'
        TXT = 'txt', 'Text'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='resumes')
    format = models.CharField(max_length=10, choices=ResumeFormat.choices)
    file_path = models.CharField(max_length=1024, blank=True)
    file = models.FileField(upload_to='resumes/', blank=True, null=True)
    work_position = models.CharField(max_length=255, blank=True)
    years_of_experience = models.FloatField(default=0)
    technologies = models.CharField(max_length=512, blank=True)
    other_attributes = models.JSONField(default=dict, blank=True)
    location = models.CharField(max_length=255, blank=True)
    contact_number = models.CharField(max_length=50, blank=True)
    parse_status = models.CharField(
        max_length=20,
        choices=ParseStatus.choices,
        default=ParseStatus.IN_PROGRESS
    )
    fail_message = models.CharField(max_length=255, blank=True)
    uploaded_date = models.DateTimeField(auto_now_add=True)
    is_main_resume = models.BooleanField(default=False)


    def __str__(self) -> str:
        return f"Resume({self.user.email})"


class Recommendation(models.Model):
    job_opening = models.ForeignKey(JobOpening, on_delete=models.CASCADE, related_name='recommendations')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommendations')
    matched_criteria = models.JSONField(default=dict)

    def __str__(self) -> str:
        return f"Recommendation({self.applicant.email} -> {self.job_opening.id})"


class ScrapingRun(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='scraping_runs')
    portal = models.ForeignKey(JobPortal, on_delete=models.CASCADE, related_name='scraping_runs')
    run_date = models.DateTimeField()
    results = models.JSONField(default=dict)
    raw_results = models.TextField(blank=True)
    keywords = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Scrape({self.portal.name} @ {self.run_date})"

