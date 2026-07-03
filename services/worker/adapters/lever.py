from playwright.sync_api import sync_playwright

from .base import ATSAdapter, AdapterResult, ApplicantPacket


class LeverAdapter(ATSAdapter):
    def submit(self, apply_url: str, applicant: ApplicantPacket) -> AdapterResult:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(apply_url, timeout=60000)
                page.locator('input[name="name"]').first.fill(applicant.name)
                page.locator('input[name="email"]').first.fill(applicant.email)
                if page.locator('textarea[name="comments"]').count() > 0:
                    page.locator('textarea[name="comments"]').first.fill(
                        "Applying via ApplyFlow automatic workflow."
                    )
                browser.close()
            return AdapterResult(True, "Lever form fields completed")
        except Exception as exc:
            return AdapterResult(False, f"Lever submit failed: {exc}")
