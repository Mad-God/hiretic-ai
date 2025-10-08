# Standard libraries
import os
import json
import google.generativeai as genai
from dotenv import load_dotenv



load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")



def get_ai_suggestions_from_llm(resume_data, job_data, prompt_path="jobs//job_specific_suggestions_prompt.txt"):
    genai.configure(api_key=api_key)

    model = genai.GenerativeModel('gemini-2.0-flash')
    with open(prompt_path, "r", encoding='utf-8') as file:
        resume_parsing_prompt = file.read()
        
    job_specific_suggestions_prompt = resume_parsing_prompt\
        .replace("{REPLACE_WITH_RESUME_JSON}", json.dumps(resume_data))\
        .replace("{REPLACE_WITH_JOB_DESCRIPTION_JSON}", json.dumps(job_data))\

    try:
        response = model.generate_content([job_specific_suggestions_prompt])
        return json.loads(response.text.replace("```", "").replace("json", "").strip())
    except Exception as e:
        print(f"Error during generation: {e}")
        return {}




if __name__ == "__main__":
    with open("jobs/sample_resume_for_suggestions.json", "r", encoding='utf-8') as file:
        resume_data = json.load(file)
    with open("jobs/sample_jd_for_suggestions.json", "r", encoding='utf-8') as file:
        job_data = json.load(file)
    response = get_ai_suggestions_from_llm(resume_data, job_data)
    with open("jobs/sample_response_for_suggestions.json", "w", encoding='utf-8') as file:
        json.dump(response, file, indent=3)