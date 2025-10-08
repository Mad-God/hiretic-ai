from .models import Resume
from time import sleep
from .pdf_text_extraction import extract_text_from_pdf
from .agent import parse_resume_with_llm
from .models import ParseStatus, ResumeFormat
import traceback


def process_resume(resume_id):
    try:
        print(f"Resume {resume_id} parsing")
        resume = Resume.objects.get(id=resume_id)
        if resume.format == ResumeFormat.PDF:
            resume_text = extract_text_from_pdf(resume.file_path)
            resume_data = parse_resume_with_llm(resume_text)
            resume.work_position = resume_data.get("work_position")
            resume.years_of_experience = resume_data.get("years_of_experience")
            resume.technologies = resume_data.get("technologies")
            resume.other_attributes = resume_data.get("other_attributes")
            resume.location = resume_data.get("location")
            resume.contact_number = resume_data.get("contact_number")
            resume.parse_status = ParseStatus.COMPLETE
            print(f"Resume {resume_id} parsed")
        else:
            resume.parse_status = ParseStatus.FAILED
            resume.fail_message = "Resume parsing for this format not implemented yet."
    except Exception as e:
        print(f"Error in process_resume. Error: {traceback.format_exc()}.")
        resume.parse_status = ParseStatus.FAILED
    resume.save()