from django.contrib import admin
from .models import JobPortal, JobOpening, Resume, Recommendation, ScrapingRun


@admin.register(JobPortal)
class JobPortalAdmin(admin.ModelAdmin):
    list_display = ("name", "integration_done")
    search_fields = ("name",)


@admin.register(JobOpening)
class JobOpeningAdmin(admin.ModelAdmin):
    list_display = ("company", "target_position", "portal", "discovered_date")
    list_filter = ("portal", "company")
    search_fields = ("company", "target_position")


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("user", "format", "work_position", "years_of_experience")
    list_filter = ("format",)
    search_fields = ("user__email", "work_position", "technologies")
    readonly_fields = ("uploaded_date",)



@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ("applicant", "job_opening")


@admin.register(ScrapingRun)
class ScrapingRunAdmin(admin.ModelAdmin):
    list_display = ("portal", "user", "run_date")

# Register your models here.
