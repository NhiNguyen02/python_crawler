from playwright.sync_api import sync_playwright
import time, random, re, requests

BASE_URL = "https://vn.indeed.com/jobs?q=python"
API_URL = "https://script.google.com/macros/s/AKfycbxa4coYgHwSupMeexAW7WTaOp89oYVVRZ5f4yskwQB_KoSKjEpx5PzEst8g5TRb4LdJ/exec"

existing_keys = set()
all_jobs = []


def random_delay(min_s=1.2, max_s=3.5):
    time.sleep(random.uniform(min_s, max_s))


def get_salary_from_card(card):
    selectors = [
        ".salary-snippet-container",
        ".salary-snippet",
        ".estimated-salary",
        "span[data-testid='salary-snippet']",
    ]

    for sel in selectors:
        try:
            el = card.query_selector(sel)
            if el:
                text = el.inner_text().strip()
                if re.search(r"\d", text):
                    return text
        except:
            pass
    return "N/A"


def fetch_job_detail(job_key):
    try:
        url = f"https://www.indeed.com/viewjob?jk={job_key}"
        html = requests.get(url, timeout=10).text

        # salary detect
        salary = "N/A"
        if "lương" in html.lower():
            salary = "Có lương"

        # apply method
        apply_method = "Unknown"
        if "indeedapply" in html.lower():
            apply_method = "Apply Now With Indeed"

        return {"salary": salary, "applyMethod": apply_method}
    except:
        return {"salary": "N/A", "applyMethod": "N/A"}


def crawl_jobs(max_pages=3):
    global all_jobs
    current_page = 1

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage"
            ]
        )
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
        )

        page.goto(BASE_URL)
        # page.wait_for_selector(".job_seen_beacon")

        time.sleep(5)  # 👈 đợi trang load

        page.wait_for_selector("h2.jobTitle", timeout=60000)
        while current_page <= max_pages:
            print(f"👉 Crawling page {current_page}")

            cards = page.query_selector_all("div:has(h2.jobTitle)")
            print("Số job tìm được:", len(cards))
            for card in cards:
                random_delay()

                try:
                    title_el = card.query_selector("h2.jobTitle a")
                    job_title = title_el.inner_text().strip()
                    job_link = title_el.get_attribute("href")

                    job_key = re.search(r"jk=([^&]+)", job_link)
                    job_key = job_key.group(1) if job_key else None
                except:
                    continue

                if not job_key:
                    continue

                if job_key in existing_keys:
                    continue

                if any(j["key"] == job_key for j in all_jobs):
                    continue

                def safe_text(card, selectors):
                    for sel in selectors:
                        try:
                            el = card.query_selector(sel)
                            if el:
                                text = el.inner_text().strip()
                                if text:
                                    return text
                        except:
                            pass
                    return ""

                company = safe_text(card, [
                    "[data-testid='company-name']",
                    ".companyName",
                    "span.companyName"
                ])

                location = safe_text(card, [
                    "[data-testid='text-location']",
                    ".companyLocation"
                ])

                salary = get_salary_from_card(card)

                easily_apply = "Yes" if "indeedApply" in card.inner_text() else "No"

                apply_method = "Unknown"

                if random.random() < 0.5:
                    detail = fetch_job_detail(job_key)
                    if salary == "N/A":
                        salary = detail["salary"]
                    apply_method = detail["applyMethod"]

                job = {
                    "key": job_key,
                    "title": job_title,
                    "company": company,
                    "location": location,
                    "salary": salary,
                    "link": "https://www.indeed.com" + job_link,
                    "page": current_page,
                    "easilyApply": easily_apply,
                    "applyMethod": apply_method
                }

                all_jobs.append(job)

            # next page
            next_btn = page.query_selector('a[aria-label="Next Page"]')

            if next_btn:
                next_btn.click()
                # page.wait_for_load_state("networkidle")
                current_page += 1
                random_delay(2, 4)
            else:
                break

        browser.close()

    return all_jobs