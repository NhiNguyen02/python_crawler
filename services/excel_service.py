from openpyxl import Workbook
from datetime import datetime

def save_to_excel(jobs):
    wb = Workbook()
    ws = wb.active
    ws.title = "Indeed Jobs"

    # Header
    ws.append([
        "Title",
        "Company",
        "Location",
        "Salary",
        "Link",
        "Page",
        "Easily Apply",
        "Apply Method",
        "Ngày crawl"
    ])

    today = datetime.now().strftime("%Y-%m-%d")

    # Data
    for job in jobs:
        ws.append([
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            job.get("salary", ""),
            job.get("link", ""),
            job.get("page", ""),
            job.get("easilyApply", ""),
            job.get("applyMethod", ""),
            today
        ])

    filename = f"indeed_jobs_{today}.xlsx"
    wb.save(filename)

    print(f"\n✅ Đã lưu file Excel: {filename}")