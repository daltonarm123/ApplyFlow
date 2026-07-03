"""
Unit tests for the AI job matching / scoring service.
These tests have no external dependencies (no DB, no OpenAI).
"""
import pytest

from app.services.job_matcher import (
    _skill_score,
    _experience_score,
    _location_score,
    _salary_score,
    _cosine_similarity,
    score_job_match,
    WEIGHTS,
)


# ---------------------------------------------------------------------------
# _skill_score
# ---------------------------------------------------------------------------

class TestSkillScore:
    def test_exact_match(self):
        score = _skill_score(["Python", "FastAPI"], ["Python", "FastAPI"])
        assert score == 100.0

    def test_partial_match(self):
        score = _skill_score(["Python", "FastAPI", "Docker"], ["Python"])
        assert score == 100.0  # 1/1 required skill matched

    def test_half_match(self):
        score = _skill_score(["Python"], ["Python", "Go"])
        assert score == 50.0

    def test_no_match(self):
        score = _skill_score(["Ruby"], ["Python", "Go"])
        assert score == 0.0

    def test_no_job_skills(self):
        # Should return neutral score
        score = _skill_score(["Python"], [])
        assert score == 70.0

    def test_no_resume_skills(self):
        score = _skill_score([], ["Python"])
        assert score == 0.0

    def test_case_insensitive(self):
        score = _skill_score(["python"], ["Python"])
        assert score == 100.0

    def test_partial_substring(self):
        # "fastapi" is in "fastapi/sqlalchemy"
        score = _skill_score(["fastapi/sqlalchemy"], ["FastAPI"])
        assert score == 100.0


# ---------------------------------------------------------------------------
# _experience_score
# ---------------------------------------------------------------------------

class TestExperienceScore:
    def test_exact_match(self):
        assert _experience_score("entry", "entry") == 100.0
        assert _experience_score("mid", "mid") == 100.0
        assert _experience_score("senior", "senior") == 100.0

    def test_overqualified(self):
        # Senior applying for entry — still a valid fit
        assert _experience_score("senior", "entry") == 80.0

    def test_underqualified(self):
        # Entry applying for senior — significant penalty
        score = _experience_score("entry", "senior")
        assert score < 100.0
        assert score >= 0.0

    def test_none_defaults_to_entry(self):
        # Both default to entry → exact match
        assert _experience_score(None, None) == 100.0

    def test_mid_for_senior(self):
        score = _experience_score("mid", "senior")
        assert 0.0 <= score < 100.0


# ---------------------------------------------------------------------------
# _location_score
# ---------------------------------------------------------------------------

class TestLocationScore:
    def test_remote_job_always_matches(self):
        assert _location_score(None, "New York", "remote") == 100.0
        assert _location_score(["San Francisco"], "Boston", "remote") == 100.0

    def test_matching_location(self):
        assert _location_score(["New York"], "New York, NY", None) == 100.0

    def test_non_matching_location(self):
        score = _location_score(["San Francisco"], "New York", None)
        assert score < 100.0

    def test_no_preference(self):
        score = _location_score(None, "New York", None)
        assert score == 70.0  # neutral

    def test_json_string_preference(self):
        # preferred_locations stored as JSON string
        import json
        score = _location_score(json.dumps(["New York"]), "New York, NY", None)
        assert score == 100.0


# ---------------------------------------------------------------------------
# _salary_score
# ---------------------------------------------------------------------------

class TestSalaryScore:
    def test_job_pays_more(self):
        score = _salary_score(80000, 100000, 120000, 150000)
        assert score == 100.0

    def test_job_pays_less_but_close(self):
        score = _salary_score(100000, 120000, 80000, 100000)
        # ratio = 90k / 110k ≈ 0.82 → should be 80
        assert score == 80.0

    def test_no_salary_info(self):
        assert _salary_score(None, None, None, None) == 70.0

    def test_no_preference(self):
        assert _salary_score(None, None, 80000, 100000) == 70.0

    def test_very_low_job_salary(self):
        score = _salary_score(100000, 120000, 40000, 50000)
        assert score <= 50.0


# ---------------------------------------------------------------------------
# _cosine_similarity
# ---------------------------------------------------------------------------

class TestCosineSimilarity:
    def test_identical_vectors(self):
        v = [1.0, 0.0, 0.0]
        assert abs(_cosine_similarity(v, v) - 1.0) < 1e-6

    def test_orthogonal_vectors(self):
        a = [1.0, 0.0]
        b = [0.0, 1.0]
        assert abs(_cosine_similarity(a, b)) < 1e-6

    def test_empty_vectors(self):
        assert _cosine_similarity([], []) == 0.0
        assert _cosine_similarity([1.0], []) == 0.0

    def test_mismatched_lengths(self):
        assert _cosine_similarity([1.0, 2.0], [1.0]) == 0.0


# ---------------------------------------------------------------------------
# score_job_match (integration of all sub-scores)
# ---------------------------------------------------------------------------

class TestScoreJobMatch:
    def _make_resume(self):
        return {"skills": ["Python", "FastAPI", "PostgreSQL"], "experience_level": "mid"}

    def _make_job(self, **overrides):
        defaults = {
            "required_skills": ["Python", "FastAPI"],
            "experience_level": "mid",
            "location": "Remote",
            "job_type": "remote",
            "salary_min": 90000,
            "salary_max": 130000,
        }
        defaults.update(overrides)
        return defaults

    def test_high_match(self):
        result = score_job_match(self._make_resume(), self._make_job())
        assert result["match_score"] >= 80.0

    def test_score_keys_present(self):
        result = score_job_match(self._make_resume(), self._make_job())
        assert "match_score" in result
        assert "skill_score" in result
        assert "experience_score" in result
        assert "location_score" in result
        assert "salary_score" in result

    def test_scores_in_range(self):
        result = score_job_match(self._make_resume(), self._make_job())
        for key, val in result.items():
            assert 0.0 <= val <= 100.0, f"{key} = {val} out of range"

    def test_low_match_no_skills(self):
        resume = {"skills": [], "experience_level": "entry"}
        job = self._make_job(
            required_skills=["C++", "CUDA", "PyTorch"],
            experience_level="senior",
        )
        result = score_job_match(resume, job)
        assert result["match_score"] < 60.0

    def test_weights_sum_to_one(self):
        assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-6

    def test_semantic_blend(self):
        """Embedding similarity should be blended in when provided."""
        # Identical embeddings → semantic = 100% → should improve overall
        resume = {"skills": [], "experience_level": "entry"}
        job = self._make_job(required_skills=["C++", "CUDA"])  # poor skill match
        v = [1.0, 0.0, 0.0]
        result_with = score_job_match(resume, job, resume_embedding=v, job_embedding=v)
        result_without = score_job_match(resume, job)
        assert result_with["match_score"] > result_without["match_score"]

    def test_user_prefs_salary(self):
        prefs = {"preferred_salary_min": "150000", "preferred_salary_max": "200000"}
        job = self._make_job(salary_min=50000, salary_max=70000)
        result = score_job_match(self._make_resume(), job, user_prefs=prefs)
        # Salary mismatch should pull score down
        assert result["salary_score"] < 50.0
