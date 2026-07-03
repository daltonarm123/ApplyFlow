from playwright.sync_api import sync_playwright

from .base import ATSAdapter, AdapterResult, ApplicantPacket


class WorkdayAdapter(ATSAdapter):
    def submit(self, apply_url: str, applicant: ApplicantPacket) -> AdapterResult:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(apply_url, timeout=60000)
                email_fields = page.locator('input[type="email"]')
                if email_fields.count() > 0:
                    email_fields.first.fill(applicant.email)
                browser.close()
            return AdapterResult(
                False,
                "Workday application reached but usually requires account/login; marked for review",
            )
        except Exception as exc:
            return AdapterResult(False, f"Workday submit failed: {exc}")
