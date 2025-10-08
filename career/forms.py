from django import forms
from .models import Resume

class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        # fields = ["resume_file", "resume_format", "work_position", "years_of_experience", "technologies", "location", "contact_number"]
        fields = ["file"]
