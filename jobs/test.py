import requests
import json
import re
import datetime
import json
import difflib
from difflib import SequenceMatcher


user_resume = {
    'id': 28,
    'user_id': 1,
    'format': 'pdf',
    'file_path': (
        '/Users/ssingh704/Desktop/Hiretic_AI/hiretic-ai/media/resumes/'
        'Satyam_Singh___Full_Stack___Resume_May_2024_7VQdBdr.pdf'
    ),
    'file': 'resumes/Satyam_Singh___Full_Stack___Resume_May_2024_7VQdBdr.pdf',
    'work_position': 'Data Analyst',
    'years_of_experience': 3.5,
    'technologies': (
        'Python, SQL, Django, Flask, Pandas, JavaScript, HTML, Git, '
        'Airflow, AWS, Docker, CI/CD'
    ),
    'other_attributes': {
        'email': 'stmsng2001@gmail.com',
        'education': (
            'Bachelor of Computer Application (Computer Science), '
            'Lucknow University, 2019 - 2022'
        ),
        'companies': [
            {
                'name': 'Uber India (via Indium Technologies)',
                'role': 'Data Analyst',
                'duration': 'July 2024 – Present',
            },
            {
                'name': 'Uvation / Cogno AI (acquired by Exotel)',
                'role': 'Platform Engineer / Software Development Engineer - Python',
                'duration': 'April 2022 – July 2024',
            },
        ],
        'summary': (
            'Software Engineer with 3+ years of hands-on industry experience in '
            'full-stack development, cloud platforms, and modern DevOps practices. '
            'Skilled in building modular, API-first, and scalable applications leveraging '
            'Python, Django, and AWS services. Strong background in microservices, '
            'RESTful design, and CI/CD pipelines.'
        ),
        'certifications': [],
        'linked_profiles': {},
    },
    'location': 'Hyderabad, India',
    'contact_number': '+91-9214558839',
    'parse_status': 'complete',
    'fail_message': '',
    'uploaded_date': datetime.datetime(
        2025, 10, 12, 10, 31, 51, 365978, tzinfo=datetime.timezone.utc
    ),
    'is_main_resume': True,
}

def best_autocomplete_match(response_text: str, input_string: str) -> str:
    """
    Parse the autocomplete API response and return the suggestion that best matches
    the given input string based on:
      1. Number of words similarity
      2. Exact word match count
      3. Subsequence matching
    """
    # Step 1: Extract the JSON part from the response
    json_str = re.search(r'\(\s*({.*})\s*\)\s*;', response_text, re.DOTALL)
    if not json_str:
        raise ValueError("Invalid response format")
    data = json.loads(json_str.group(1))

    # Step 2: Get suggestions
    suggestions = [item["name"][0] for item in data["resultList"]["top"]]

    input_words = input_string.lower().split()

    def score_suggestion(suggestion: str) -> float:
        """
        Compute a score based on:
        - Word count similarity
        - Exact word match
        - Subsequence match
        """
        suggestion_words = suggestion.lower().split()

        # Rule 1: Number of words similarity
        word_count_score = 1 - abs(len(suggestion_words) - len(input_words)) / max(len(suggestion_words), len(input_words))

        # Rule 2: Exact word match count
        exact_matches = len(set(input_words) & set(suggestion_words))
        exact_match_score = exact_matches / max(len(input_words), len(suggestion_words))

        # Rule 3: Subsequence match
        def is_subsequence(a, b):
            it = iter(b)
            return all(any(x == y for y in it) for x in a)
        subsequence_score = 1.0 if is_subsequence(input_words, suggestion_words) else 0.0

        # Weighted total score
        return (0.4 * word_count_score) + (0.4 * exact_match_score) + (0.2 * subsequence_score)

    # Step 3: Rank and choose best match
    best_match = max(suggestions, key=score_suggestion)
    return best_match



headers = {
    'Accept': '*/*',
    'Accept-Language': 'en-US,en;q=0.9',
    'Connection': 'keep-alive',
    'Referer': 'https://www.naukri.com/',
    'Sec-Fetch-Dest': 'script',
    'Sec-Fetch-Mode': 'no-cors',
    'Sec-Fetch-Site': 'same-site',
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
    'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
}
url = "https://taxonomy-suggest.naukri.com/suggest/dsCommonSuggester"

params = {
    "limit": 8,
    "appId": 103,
    "tagThree": "",
    "tagFour": "",
    "resultField": "id,name",
    "subCategory": "dsJSsuggestor",
    "query": user_resume['work_position'],   # likely a typo, should be "python developer"
    "category": "top",
    "c_query": "null",
    "p_query": "null",
    "sourceId": 4001,
    "vertical": "",
    "astext": user_resume['work_position'],
    "callback": "_1760271633304"
}

response = requests.get(
    url,
    headers=headers,
    params=params,
)

job_title = best_autocomplete_match(response.text, user_resume['work_position'])


headers = {
    'Accept': '*/*',
    'Accept-Language': 'en-US,en;q=0.9',
    'Connection': 'keep-alive',
    'Referer': 'https://www.naukri.com/',
    'Sec-Fetch-Dest': 'script',
    'Sec-Fetch-Mode': 'no-cors',
    'Sec-Fetch-Site': 'same-site',
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
    'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
}


url = "https://taxonomy-suggest.naukri.com/suggest/taxonomyCommonSuggester"

params = {
    "limit": 8,
    "appId": 103,
    "astype": "city,locality,state,country,groupLocation",
    "resultField": "id,type,name,parentOneName",
    "query": user_resume['location'],
    "category": "location",
    "c_query": "null",
    "p_query": "null",
    "sourceId": 4001,
    "vertical": "",
    "astext": user_resume['location'],
    "callback": "_1760272898044"
}

response = requests.get(
    url,
    headers=headers,
    params=params,
)


with open("jobs/test.txt", "w") as file:
    # json.dump(response.json(), file, indent=3)
    file.write(response.text)



def best_autocomplete_match_location(response_text: str, input_string: str) -> str:
    """
    Parses an autocomplete API response and returns the best matching suggestion
    based on:
      1. Number of words similarity
      2. Exact word matches
      3. Subsequence similarity
    """

    # --- Step 1: Extract JSON content ---
    match = re.search(r'\(\s*(\{.*\})\s*\);?\s*$', response_text, re.DOTALL)
    if not match:
        raise ValueError("Could not parse JSON from response.")
    json_text = match.group(1)

    data = json.loads(json_text)
    suggestions = [item["name"][0] for item in data["resultList"]["title"]]
    if not suggestions:
        return ""
    # --- Step 2: Define scoring logic ---
    def score_suggestion(suggestion: str) -> float:
        # Normalize input and suggestion
        input_words = input_string.lower().split()
        sugg_words = suggestion.lower().split()

        # (1) Word count similarity
        word_count_score = 1 - abs(len(sugg_words) - len(input_words)) / max(len(input_words), len(sugg_words))

        # (2) Exact word overlap
        overlap = len(set(input_words) & set(sugg_words))
        exact_match_score = overlap / max(len(input_words), len(sugg_words))

        # (3) Subsequence similarity using difflib
        subseq_score = SequenceMatcher(None, input_string.lower(), suggestion.lower()).ratio()

        # Weighted combined score (you can tweak weights)
        total_score = (0.4 * word_count_score) + (0.3 * exact_match_score) + (0.3 * subseq_score)
        return total_score

    # --- Step 3: Rank and return best suggestion ---
    best_match = max(suggestions, key=score_suggestion)
    return best_match





job_location = best_autocomplete_match_location(response.text, user_resume['location'])
if not job_location:
    job_location = job_location

print(f"Parsed job location: {job_location}")

headers = {
    'Accept-Language': 'en-US,en;q=0.9',
    'Connection': 'keep-alive',
    'Content-Type': 'application/json',
    'Referer': 'https://www.naukri.com/python-developer-jobs-in-hyderabad-secunderabad?k=python%20developer&l=hyderabad&experience=3',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
    'accept': 'application/json',
    'appid': '109',
    'clientid': 'd3skt0p',
    'gid': 'LOCATION,INDUSTRY,EDUCATION,FAREA_ROLE',
    'nkparam': 'fZ29lAUiYgoebM8GXuXI5LEcNqw5a2z38h92j8qc0v10N6Q1afZgdEZMYYl9+xgbD0o77FIqcwNrsfxRBMOMXA==',
    'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'systemid': 'Naukri',
    # 'Cookie': 'test=naukri.com; _t_us=68EB814C; _t_s=direct; _t_r=1030%2F%2F; persona=default; _t_ds=2b13472e1760264524-12b13472e-02b13472e; J=0; _ga=GA1.1.301513388.1760264526; ak_bmsc=0D52090B83FA32D0D1FBE071A75CD3A5~000000000000000000000000000000~YAAQRq0cuKqfFaGZAQAAbhnx1x3MO4sQM9pquzzAzSe/obj+lnI0jIbGSxQAY2XcUdN+77Q774J3BHaOcPvL3oEnRovsAYvBkoIowmogbjnkh7GS2+aLYcFkEcfD3DjoSNqrRW2FMVrE0/bWm5vZkRAI7zDi0rOLiiBEqnDux32mrLhe1sC9H+P8ttO/hqpg+JrMhojAFlR+1C6Zpj56Syo6dKCDc5CWH6hK2bBIGHnLTEHvm41CWxHPkyuwiJxUTAiHnRbtxTEDd+5/tXPy9tX8Vd5h2Br/CAtGMiI2UOf+1NA1aKASaa16KSmTPQq22K7vet+/Brd3qfiGTcP4kvLuksVleDgJsbxc/TuOclX/+WxsPBVx3sznLHZtxUEJVKppx1iaGs4j+UaAaKn8YQocnMP9CMsvvl/nlTF45o0=; _gcl_au=1.1.2024100481.1760264527; g_state={"i_l":0,"i_ll":1760264527047,"i_b":"JbfxhiBr5synVD35qivfny8rL8HtVZq8stoOVtJ1tyo"}; HOWTORT=ul=1760264556907&r=https%3A%2F%2Fwww.naukri.com%2F&hd=1760264557214; _ga_K2YBNZVRLL=GS2.1.s1760264525$o1$g1$t1760264557$j28$l0$h0; _ga_T749QGK6MQ=GS2.1.s1760264526$o1$g1$t1760264557$j29$l0$h0; bm_sv=DC0F261E28344C8D6C2214693954934F~YAAQRq0cuOqgFaGZAQAAOJbx1x29pNXBrAneWDy4g/lANE04p6nb7nLwiSjjUnRynTjIgeKiJbl5XKpVa+cm2BTa9+3g8DLEM6w+y4AgxKqtz9NagMrxQX7J2l420JpQnVSBZVpx9Ja1/bY91zlayHUM0HiivnhrBh8vuxqiMeUzdftvpTRn5WelfJRUFcNDqG3+Bfyhy32ErtdFnc1MySvm4oqdAtAfDEYIbx1TBZ878onB403ldv9V6IlB4ruY~1',
}

params = [
    ('noOfResults', '20'),
    ('urlType', 'search_by_key_loc'),
    ('searchType', 'adv'),
    ('location', job_location),
    ('keyword', job_title),
    ('pageNo', '1'),
    ('experience', str(round(user_resume['years_of_experience']))),
    ('k', job_title),
    ('l', job_location),
    ('experience', str(round(user_resume['years_of_experience']))),
    ('src', 'jobsearchDesk'),
    ('latLong', ''),
]

response = requests.get(
    'https://www.naukri.com/jobapi/v3/search', 
    params=params, 
    # cookies=cookies, 
    headers=headers
)




import datetime

def parse_job_api_response(api_response):
    """
    Parses job portal API response and returns a list of job openings
    in a structured format.
    """

    job_list = []

    for job in api_response.get("jobDetails", []):
        # Extract placeholders for experience, location, etc.
        placeholders = {item["type"]: item["label"] for item in job.get("placeholders", [])}

        # Construct the full job link (assuming jdURL is relative)
        base_url = "https://www.naukri.com"
        job_link = base_url + job.get("jdURL", "")

        # Convert timestamp (if valid) to human-readable date
        discovered_date = ""
        if "createdDate" in job and isinstance(job["createdDate"], (int, float)):
            try:
                discovered_date = datetime.datetime.fromtimestamp(
                    job["createdDate"] / 1000
                ).strftime("%Y-%m-%d")
            except Exception:
                discovered_date = ""

        job_entry = {
            "opening_link": job_link,
            "discovered_date": discovered_date,
            "job_description": job.get("jobDescription", "").strip(),
            "years_of_experience": placeholders.get("experience", ""),
            "opening_start_date": "",  # not provided in API
            "opening_end_date": "",    # not provided in API
            "target_position": job.get("title", ""),
            "location": placeholders.get("location", ""),
            "company": job.get("companyName", ""),
            "company_headcount": job.get("ambitionBoxData", {}).get("ReviewsCount", ""),
        }

        job_list.append(job_entry)

    return job_list

job_list = parse_job_api_response(response.json())


with open("jobs/test1.json", "w") as file:
    json.dump(job_list, file, indent=3)

# import os

# directory = "jobs"

# for filename in os.listdir(directory):
#     filepath = os.path.join(directory, filename)
#     if os.path.isfile(filepath) and "test" in filename and "html" in filename:
#         size = os.path.getsize(filepath)
#         print(f"{filename}: {size} bytes")


# data = response.text.split('<script type="application/ld+json">')[1].split("</script>")[0]
# data = json.loads(data)

# company_data = {}
# company_data["discovered_date"] = datetime.datetime.now()
# company_data["job_description"] = str(data["description"])
# company_data["years_of_experience"] = float(data["experienceRequirements"]["monthsOfExperience"] / 12)
# company_data["opening_start_date"] = data["datePosted"]
# company_data["opening_end_date"] = data["validThrough"]
# company_data["target_position"] = data["title"]
# company_data["location"] = str(data["jobLocation"])
# company_data["company"] = str(data["hiringOrganization"])
# company_data["company_headcount"] = ""
