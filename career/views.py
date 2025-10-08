from django.shortcuts import get_object_or_404, render
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .utils import process_resume
import threading
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Resume, ResumeFormat, ParseStatus
from .forms import ResumeForm
import os

from .models import JobOpening, JobPortal, Recommendation, Resume
from .serializers import (
    JobOpeningSerializer,
    JobPortalSerializer,
    RecommendationSerializer,
    ResumeSerializer,
)


class ResumeViewSet(viewsets.ModelViewSet):
    serializer_class = ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class JobPortalViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = JobPortal.objects.all()
    serializer_class = JobPortalSerializer
    permission_classes = [permissions.AllowAny]


class JobOpeningViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = JobOpening.objects.all().order_by('-discovered_date')
    serializer_class = JobOpeningSerializer
    permission_classes = [permissions.AllowAny]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        # Simple filters
        company = request.query_params.get('company')
        location = request.query_params.get('location')
        position = request.query_params.get('target_position')
        if company:
            queryset = queryset.filter(company__icontains=company)
        if location:
            queryset = queryset.filter(location__icontains=location)
        if position:
            queryset = queryset.filter(target_position__icontains=position)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


def openings_list_page(request):
    qs = JobOpening.objects.all().order_by('-discovered_date')
    company = request.GET.get('company')
    location = request.GET.get('location')
    position = request.GET.get('target_position')
    if company:
        qs = qs.filter(company__icontains=company)
    if location:
        qs = qs.filter(location__icontains=location)
    if position:
        qs = qs.filter(target_position__icontains=position)
    return render(request, 'career/openings_list.html', {'openings': qs})


def opening_detail_page(request, pk):
    opening = get_object_or_404(JobOpening, pk=pk)
    return render(request, 'career/opening_detail.html', {'opening': opening})


class RecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Recommendation.objects.filter(applicant=self.request.user)

    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def customized_review(self, request, pk=None):
        # Placeholder for customized resume suggestions logic
        rec = self.get_object()
        suggestions = {
            "job_opening": rec.job_opening.id,
            "applicant": rec.applicant.email,
            "suggestions": [
                "Emphasize experience with listed technologies",
                "Quantify achievements in previous roles",
            ],
        }
        return Response(suggestions)


@login_required
def resume_list(request):
    resumes = Resume.objects.filter(user=request.user)
    return render(request, "resume_list.html", {"resumes": resumes})

@login_required
def resume_detail(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if not resume.parse_status == ParseStatus.COMPLETE:
        messages.error(request, "Resume is not parsed yet.")
        return redirect("resume-list")
    # breakpoint()
    return render(request, "resume_detail.html", {"resume": resume})


def edit_resume(request, pk):
    """
    View to edit a resume and its nested other_attributes.
    """
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    if request.method == "POST":
        # --- BASIC FIELDS ---
        resume.work_position = request.POST.get("work_position", resume.work_position)
        resume.years_of_experience = request.POST.get("years_of_experience", resume.years_of_experience)
        resume.contact_number = request.POST.get("contact_number", resume.contact_number)
        resume.technologies = request.POST.get("technologies", resume.technologies)
        resume.location = request.POST.get("location", resume.location)

        # --- OTHER_ATTRIBUTES FIELDS ---
        other = resume.other_attributes or {}

        other["email"] = request.POST.get("email", other.get("email", ""))
        other["education"] = request.POST.get("education", other.get("education", ""))
        other["summary"] = request.POST.get("summary", other.get("summary", ""))

        # Companies (assuming max 3 entries)
        companies = []
        for i in range(1, 4):
            name = request.POST.get(f"company_name_{i}")
            role = request.POST.get(f"company_role_{i}")
            duration = request.POST.get(f"company_duration_{i}")
            if name or role or duration:
                companies.append({
                    "name": name or "",
                    "role": role or "",
                    "duration": duration or "",
                })
        other["companies"] = companies

        # Certifications (comma separated)
        certs_str = request.POST.get("certifications", "")
        other["certifications"] = [c.strip() for c in certs_str.split(",") if c.strip()]

        resume.other_attributes = other
        resume.save()

        messages.success(request, "Resume details updated successfully.")
        return redirect("resume-detail", pk=resume.pk)

    return render(request, "resume_detail.html", {"resume": resume})



@login_required
def resume_upload_old(request):
    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            threading.Thread(target=process_resume, args=(resume.id,)).start()


            messages.success(request, "Resume uploaded successfully!")
            return JsonResponse({"success": True})
        return JsonResponse({"success": False, "errors": form.errors})
    return JsonResponse({"success": False, "error": "Invalid request"})


@login_required
def resume_upload(request):
    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES.get("file")  # adjust field name if needed

            # --- 1. File format validation ---
            allowed_extensions = [".pdf"]
            ext = os.path.splitext(uploaded_file.name)[1].lower()

            if ext not in allowed_extensions:
                return JsonResponse(
                    {"success": False, "error": "Only PDF format is supported. More formats coming soon..."},
                    status=400
                )

            # --- 2. File size validation (less than 5 MB) ---
            max_size_mb = 5
            if uploaded_file.size > max_size_mb * 1024 * 1024:
                return JsonResponse(
                    {"success": False, "error": "File size exceeds 5 MB limit."},
                    status=400
                )

            # --- 3. Save file and update resume object ---
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            
            # Save the uploaded file
            resume.file_path = resume.file.path

            # --- 4. Set resume_format ---
            if ext == ".pdf":
                resume.format = ResumeFormat.PDF
            elif ext in [".png", ".jpg"]:
                resume.format = ResumeFormat.IMAGE
            elif ext == ".txt":
                resume.format = ResumeFormat.TXT 
            elif ext == ".docx":
                resume.format = ResumeFormat.DOC  # if treating docx as text; adjust if needed
            else:
                resume.format = None  # fallback, shouldn't happen due to earlier validation
            resume.save()

            # Process resume in background
            threading.Thread(target=process_resume, args=(resume.id,)).start()

            messages.success(request, "Resume uploaded successfully!")
            return JsonResponse({"success": True})

        return JsonResponse({"success": False, "errors": form.errors}, status=400)

    return JsonResponse({"success": False, "error": "Invalid request method."}, status=400)


def resume_set_as_main(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if not resume.parse_status == ParseStatus.COMPLETE:
        messages.error(request, "Resume is not parsed yet.")
        return JsonResponse({"success": False, "error": "Resume is not parsed yet."})
    main_resume = request.user.resumes.filter(is_main_resume=True)
    for temp_resume in main_resume:
        temp_resume.is_main_resume = False
        temp_resume.save()
    resume.is_main_resume = True
    resume.save()
    return JsonResponse({"success": True,})
