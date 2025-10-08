from django.shortcuts import redirect, render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.contrib import messages
import asyncio
import json
from career.models import JobOpening, JobPortal
from .scraper import scrape_linkedin_jobs, call_job_detail_api, parse_job_detail
from .agent import get_ai_suggestions_from_llm

def dummy_view(request):
    """Dummy view to test the jobs app functionality"""
    return JsonResponse({
        'message': 'Jobs app is working correctly!',
        'status': 'success',
        'app': 'jobs'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_dummy_view(request):
    """API dummy view for authenticated users"""
    return Response({
        'message': 'Jobs API is working correctly!',
        'user': request.user.email,
        'status': 'success',
        'app': 'jobs'
    })


@login_required
def jobs_dashboard(request):
    """Jobs dashboard view for authenticated users"""
    context = {
        'user': request.user,
        'total_jobs': 150,
        'applied_jobs': 5,
        'saved_jobs': 12,
        'recent_activity': [
            {'job': 'Software Engineer at TechCorp', 'date': '2024-01-15', 'status': 'Applied'},
            {'job': 'Data Scientist at DataInc', 'date': '2024-01-14', 'status': 'Saved'},
            {'job': 'Product Manager at StartupXYZ', 'date': '2024-01-13', 'status': 'Viewed'},
        ]
    }
    return render(request, 'jobs/dashboard.html', context)
{
    'opening_link': 'https://in.linkedin.com/jobs/view/data-analyst-risk-at-google-4304049398?position=1&pageNum=0&refId=nDxGZAKBAPFIPkU%2FKpWbKg%3D%3D&trackingId=08CxJjjmdJen%2BZLn4tXKfQ%3D%3D', 
    'discovered_date': '2025-09-23', 
    'job_description': '', 
    'years_of_experience': '', 
    'opening_start_date': '', 
    'opening_end_date': '', 
    'target_position': 'Data Analyst, Risk', 
    'location': 'Hyderabad, Telangana, India', 
    'company': 'Google', 
    'company_headcount': ''
}

def jobs_list(request):
    user = request.user

    user_resume = user.resumes.filter(is_main_resume=True)
    if not user_resume:
        messages.error(request, 'Please add or set a Primary resume to see jobs.')
        return redirect('homepage')
    user_resume = user_resume.first()


    job_title = user_resume.work_position
    job_location = user_resume.location
    jobs = scrape_linkedin_jobs(job_title=job_title, location=job_location)
    # breakpoint()
    return render(request, 'jobs/list.html', {
        "jobs": jobs,
        "job_title": job_title, 
        "job_location": job_location
    
    })
        


def job_detail(request, pk):
    job = get_object_or_404(JobOpening, pk=pk)
    return render(request, 'jobs/detail.html', {"job": job})


# @api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def fetch_job_detail(request):
    payload = dict(request.GET) or {}
    payload = payload["payload"]
    job = json.loads(payload[0])["job"]
    job_detail_response_raw = asyncio.run(call_job_detail_api(job))
    job_detail = parse_job_detail(job_detail_response_raw, job)
    return render(request, 'jobs/detail.html', {
        "job": job, 
    }
    )
    

def job_detail_from_query(request):
    payload_str = request.GET.get('payload')
    job = {}
    if payload_str:
        try:
            data = json.loads(payload_str)
            job = data.get('job') or data
        except Exception:
            job = {}
    else:
        keys = [
            "opening_link",
            "discovered_date",
            "job_description",
            "years_of_experience",
            "opening_start_date",
            "opening_end_date",
            "target_position",
            "title",
            "location",
            "company",
            "company_headcount",
        ]
        for k in keys:
            v = request.GET.get(k)
            if v is not None:
                job[k] = v
    if not job.get('title') and job.get('target_position'):
        job['title'] = job.get('target_position')
    return render(request, 'jobs/detail.html', {"job": job})


@api_view(["POST"]) 
@permission_classes([IsAuthenticated])
def job_ai_suggestions(request):
    try:
        payload = request.data or {}
        job_data = payload.get('job') if isinstance(payload, dict) else {}
        resume = request.user.resumes.filter(is_main_resume=True).first()
        resume_data = resume.__dict__
        resume_data["_state"] = None
        resume_data["uploaded_date"] = None
        response = get_ai_suggestions_from_llm(resume_data, job_data)
        return Response({"status": "success", "response": json.dumps(response)}, status=status.HTTP_200_OK)
    except Exception as exc:
        return Response({"status": "error", "message": str(exc)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
