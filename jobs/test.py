import json
import datetime

import requests

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'en-US,en;q=0.9',
    'priority': 'u=0, i',
    'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'none',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
}

params = {
    'position': '1',
    'pageNum': '0',
    # 'refId': '3ACUzqWFtugqtCnLUFIApQ==',
    # 'trackingId': 'ldw0080FWqbkQkh+te5G1A==',
}

response = requests.get(
    'https://in.linkedin.com/jobs/view/data-analyst-risk-at-google-4304049398',
    params=params,
    headers=headers,
)


print(response)

with open("jobs/test4.html", "w") as file:
    file.write(response.text)

import os

directory = "jobs"

for filename in os.listdir(directory):
    filepath = os.path.join(directory, filename)
    if os.path.isfile(filepath) and "test" in filename and "html" in filename:
        size = os.path.getsize(filepath)
        print(f"{filename}: {size} bytes")


data = response.text.split('<script type="application/ld+json">')[1].split("</script>")[0]
data = json.loads(data)

company_data = {}
company_data["discovered_date"] = datetime.datetime.now()
company_data["job_description"] = str(data["description"])
company_data["years_of_experience"] = float(data["experienceRequirements"]["monthsOfExperience"] / 12)
company_data["opening_start_date"] = data["datePosted"]
company_data["opening_end_date"] = data["validThrough"]
company_data["target_position"] = data["title"]
company_data["location"] = str(data["jobLocation"])
company_data["company"] = str(data["hiringOrganization"])
company_data["company_headcount"] = ""
