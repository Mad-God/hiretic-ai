import requests

cookies = {
    'bcookie': '"v=2&266fc2cf-7402-499a-8c41-ed332560d654"',
}

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'en-US,en;q=0.9',
    'priority': 'u=0, i',
    # 'referer': 'https://www.linkedin.com/jobs/engineering-jobs-hyderabad?trk=homepage-jobseeker_suggested-search',
    'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
}

params = {
    'keywords': 'python developer',
    'location': 'New york City',
}

response = requests.get('https://www.linkedin.com/jobs/search', params=params, cookies=cookies, headers=headers, verify=False)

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


from bs4 import BeautifulSoup

html = response.text
soup = BeautifulSoup(html, "html.parser")

data = {
    "opening_link": "",
    "discovered_date": "",
    "job_description": "",
    "years_of_experience": "",
    "opening_start_date": "",
    "opening_end_date": "",
    "target_position": "",
    "location": "",
    "company": "",
    "company_headcount": "",
}



list_container = soup.find("ul", class_="jobs-search__results-list")
for job in list_container.find_all("li"):
    link_tag = job.find("a", class_="base-card__full-link")
    if link_tag and link_tag.get("href"):
        data["opening_link"] = link_tag["href"]

    title_tag = job.find("h3", class_="base-search-card__title")
    if title_tag:
        data["target_position"] = title_tag.get_text(strip=True)

    company_tag = job.find("h4", class_="base-search-card__subtitle")
    if company_tag and company_tag.a:
        data["company"] = company_tag.a.get_text(strip=True)

    location_tag = job.find("span", class_="job-search-card__location")
    if location_tag:
        data["location"] = location_tag.get_text(strip=True)

    time_tag = job.find("time", class_="job-search-card__listdate")
    if time_tag and time_tag.get("datetime"):
        data["discovered_date"] = time_tag["datetime"]

    benefit_tag = job.find("span", class_="job-posting-benefits__text")
    if benefit_tag:
        data["job_description"] = benefit_tag.get_text(strip=True)

    print(data)
