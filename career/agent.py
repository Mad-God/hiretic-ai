# Standard libraries
import os
import json
import google.generativeai as genai
from dotenv import load_dotenv



load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")



def parse_resume_with_llm(resume_data, resume_content_path="", prompt_path="career/resume_parsing_prompt.txt"):
    genai.configure(api_key=api_key)

    model = genai.GenerativeModel('gemini-2.0-flash')
    with open(prompt_path, "r", encoding='utf-8') as file:
        resume_parsing_prompt = file.read()
    if not len(resume_data):
        with open(resume_content_path, "r") as file:
            resume_data = file.read()
    
    resume_parsing_prompt_with_resume_data = resume_parsing_prompt + resume_data

    try:
        response = model.generate_content([resume_parsing_prompt_with_resume_data])
        return json.loads(response.text.replace("```", "").replace("json", "").strip())
    except Exception as e:
        print(f"Error during generation: {e}")
        return {}
