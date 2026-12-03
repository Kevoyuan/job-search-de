import unittest

from jobos_scoring import assess, recruiter_verdict, review_skeleton


def coverage(category, importance, status, ident):
    return {
        "id": ident, "requirement": ident, "category": category,
        "importance": importance, "status": status,
        "candidateEvidence": ["evidence"], "reasoning": "fixture",
    }


class JobOSScoringTests(unittest.TestCase):
    def test_required_match_plus_preferred_partial_is_80(self):
        review = {"requirementCoverage": [
            coverage("Hard Skills", "required", "MATCH", "r1"),
            coverage("Hard Skills", "preferred", "PARTIAL", "r2"),
        ]}
        result = assess({"title": "AI Engineer"}, review)
        self.assertEqual(result["categoryMatches"][0]["score"], 80)
        self.assertEqual(result["matchScore"], 80)
        self.assertEqual(result["technicalFit"]["score"], 80)
        self.assertIsNone(result["hiringReadiness"]["score"])
        self.assertEqual(result["recruiterVerdict"], "SHORTLIST")
        self.assertEqual(result["coverageConfidence"], "high")

    def test_default_category_and_dimension_weights(self):
        review = {"requirementCoverage": [
            coverage("Hard Skills", "required", "MATCH", "r1"),
            coverage("Experience", "required", "PARTIAL", "r2"),
            coverage("Technical Depth", "required", "MATCH", "r3"),
            coverage("Domain Alignment", "required", "GAP", "r4"),
            coverage("Education", "required", "MATCH", "r5"),
            coverage("Soft Skills / Stakeholder Fit", "required", "MATCH", "r6"),
        ]}
        result = assess({}, review)
        self.assertEqual(result["matchScore"], 78)
        self.assertEqual(result["technicalFit"]["score"], 80)
        self.assertEqual(result["hiringReadiness"]["score"], 78)

    def test_unknown_is_excluded_not_scored_as_gap(self):
        rows = [coverage("Hard Skills", "required", "MATCH", "r%s" % i) for i in range(1, 4)]
        rows.append(coverage("Hard Skills", "required", "UNKNOWN", "r4"))
        result = assess({}, {"requirementCoverage": rows})
        self.assertEqual(result["matchScore"], 100)
        self.assertEqual(result["coverageCounts"]["UNKNOWN"], 1)
        self.assertEqual(result["coverageConfidence"], "medium")

    def test_no_evidence_keeps_scores_null(self):
        skeleton = review_skeleton({}, [{"text": "5+ years cloud", "kind": "experience", "level": "required"}])
        result = assess({}, skeleton)
        self.assertIsNone(result["matchScore"])
        self.assertIsNone(result["technicalFit"]["score"])
        self.assertEqual(result["coverageConfidence"], "low")
        self.assertEqual(result["recruiterVerdict"], None)

    def test_hard_fail_is_separate_from_technical_fit(self):
        review = {"requirementCoverage": [coverage("Hard Skills", "required", "MATCH", "r1")],
                  "hardConstraints": [{"requirement": "certification", "status": "FAIL",
                                       "candidateEvidence": "none"}]}
        result = assess({}, review)
        self.assertEqual(result["technicalFit"]["score"], 100)
        self.assertEqual(result["applicationPriority"]["level"], "DO_NOT_APPLY")
        self.assertTrue(any("FAIL" in reason for reason in result["applicationPriority"]["reasons"]))

    def test_preferences_change_priority_only(self):
        review = {"requirementCoverage": [coverage("Hard Skills", "required", "MATCH", "r1")]}
        job = {"location": "Munich", "workModel": "On-site"}
        first = assess(job, {**review, "preferenceSnapshot": {
            "locations": ["Munich"], "workModels": ["on-site"], "salary": None,
            "nonNegotiable": [], "version": "a"}})
        second = assess(job, {**review, "preferenceSnapshot": {
            "locations": ["Frankfurt"], "workModels": ["remote"], "salary": None,
            "nonNegotiable": [], "version": "b"}})
        self.assertEqual(first["applicationPriority"]["level"], "HIGH")
        self.assertEqual(second["applicationPriority"]["level"], "LOW")
        self.assertEqual(first["technicalFit"]["score"], second["technicalFit"]["score"])
        self.assertEqual(first["hiringReadiness"]["score"], second["hiringReadiness"]["score"])

    def test_verdict_bands(self):
        self.assertEqual([recruiter_verdict(x) for x in (95, 85, 75, 65, 40, None)],
                         ["STRONG_SHORTLIST", "SHORTLIST", "MAYBE", "STRETCH", "REJECT", None])


if __name__ == "__main__":
    unittest.main()
