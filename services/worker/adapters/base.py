from dataclasses import dataclass


@dataclass
class ApplicantPacket:
    name: str
    email: str
    resume_text: str


@dataclass
class AdapterResult:
    success: bool
    note: str


class ATSAdapter:
    def submit(self, apply_url: str, applicant: ApplicantPacket) -> AdapterResult:
        raise NotImplementedError
