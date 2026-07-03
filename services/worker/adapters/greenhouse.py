from playwright.sync_api import sync_playwright

from .base import ATSAdapter, AdapterResult, ApplicantPacket


class GreenhouseAdapter(ATSAdapter):
    def submit(self, apply_url: str, applicant: ApplicantPacket) -> AdapterResult:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(apply_url, timeout=60000)
                page.locator('input[name="first_name"]').first.fill(applicant.name.split(" ")[0])
                last = applicant.name.split(" ")[-1] if " " in applicant.name else "Candidate"
                page.locator('input[name="last_name"]').first.fill(last)
                page.locator('input[name="email"]').first.fill(applicant.email)
                if page.locator('textarea[name="cover_letter"]').count() > 0:
                    page.locator('textarea[name="cover_letter"]').first.fill(
                        "Excited to apply through ApplyFlow automation."
                    )
                browser.close()
            return AdapterResult(True, "Greenhouse form fields completed")
        except Exception as exc:
            return AdapterResult(False, f"Greenhouse submit failed: {exc}")
