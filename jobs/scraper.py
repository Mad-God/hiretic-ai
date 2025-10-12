import requests
from bs4 import BeautifulSoup
import asyncio
from rnet import Impersonate, Client
import json
from datetime import datetime
import traceback

def call_linkedin_job_list_api(**kwargs):
    cookies = {
        'bcookie': '"v=2&266fc2cf-7402-499a-8c41-ed332560d654"',
    }

    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        'priority': 'u=0, i',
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
        'keywords': kwargs.get("job_title"),
        'location': kwargs.get("location"),
        'start': kwargs.get("start", 0)
    }

    response = requests.get('https://www.linkedin.com/jobs/search', params=params, cookies=cookies, headers=headers, verify=False)
    if response.status_code == 200:
        return response.text
    else:
        raise Exception(f"Job List API failed. Response: {response.status_code}. {response.text[:min(100, len(response.text))]}")



def parse_linkedin_job_openings(html):
    try:
        openings = []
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

            openings.append(data)
        print(openings)
        return openings
    except Exception as e:
        print(f"Error in parse_linkedin_job_openings: Error: {traceback.format_exc()}")
        return openings

async def fetch_job_details_linkedin(all_jobs):
    tasks = []
    session = Client(impersonate=Impersonate.Chrome100, verify=False) #, proxies=[Proxy.https(MAIN_PROXIES_STR)])
    for job in all_jobs:
        tasks.append(
            get_job_details(job, session)
        )
    await asyncio.gather(*tasks)


async def get_job_details(job, session=None):
    job_detail_raw = await call_job_detail_api(job, session)
    parse_job_detail(job_detail_raw, job)


async def call_job_detail_api(job, session=None):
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
    }
    if session:
        response = await session.get(
            job["opening_link"],
            params=params,
            headers=headers,
        )
        response_text = await response.text()
    else:
        response = requests.get(
            job["opening_link"],
            params=params,
            headers=headers,
        )
        response_text = response.text 
    if response.status_code == 200:
        print("returned proper response")
        return response_text
    else:
        print(f"Job Detail Api Failed. Response: {response.status_code}. {response_text[:min(100, len(response_text))]}")
        raise Exception(f"Job Detail Api Failed. Response: {response.status_code}. {response_text[:min(100, len(response_text))]}")


def parse_job_detail(job_detail_raw, job):
    data = job_detail_raw.split('<script type="application/ld+json">')[1].split("</script>")[0]
    data = json.loads(data)
    opening_data = {}
    opening_data["discovered_date"] = datetime.now()
    opening_data["job_description"] = data["description"]
    opening_data["years_of_experience"] = data.get("experienceRequirements", {})
    if type(opening_data["years_of_experience"]) == dict:
        opening_data["years_of_experience"] = float(data.get("experienceRequirements", {}).get("monthsOfExperience", 0) / 12)
    else:
        opening_data["years_of_experience"] = 0
    opening_data["opening_start_date"] = data["datePosted"]
    opening_data["opening_end_date"] = data["validThrough"]
    opening_data["target_position"] = data["title"]
    opening_data["location"] = data["jobLocation"]
    opening_data["company"] = data["hiringOrganization"]
    opening_data["company_headcount"] = ""
    job.update(opening_data)
    return job



def scrape_linkedin_jobs(job_title, location, max_jobs=None):
    jobs_html = call_linkedin_job_list_api(job_title=job_title, location=location)
    linkedin_jobs = parse_linkedin_job_openings(jobs_html)
    # asyncio.run(fetch_job_details_linkedin(linkedin_jobs))
    return linkedin_jobs
