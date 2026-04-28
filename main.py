from crawler.indeed_crawler import crawl_jobs
from services.excel_service import save_to_excel

if __name__ == "__main__":
    jobs = crawl_jobs(max_pages=2)

    print(f"\n👉 Tổng số job: {len(jobs)}\n")

    # 👇 in ra từng job
    for i, job in enumerate(jobs, 1):
        print(f"{i}. {job['title']} | {job['company']} | {job['location']}")

    # 👇 lưu excel
    save_to_excel(jobs)