import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from main import SkillMatchDB, match_score


class SkillMatchTests(unittest.TestCase):
    def test_match_score_and_missing_skills(self):
        score, matched, missing = match_score("Python, SQL", "Python, SQL, Playwright")
        self.assertEqual(score, 67)
        self.assertEqual(matched, ["python", "sql"])
        self.assertEqual(missing, ["playwright"])

    def test_no_required_skills(self):
        self.assertEqual(match_score("Python", ""), (0, [], []))

    def test_profile_update_and_tracking(self):
        with tempfile.TemporaryDirectory() as temp:
            db = SkillMatchDB(Path(temp) / "test.db")
            db.save_profile("Test Student", "B.Tech CSE", "Python, SQL")
            self.assertEqual(db.profile()["name"], "Test Student")
            internship = db.internships()[0]
            db.track(internship["id"], "Applied")
            self.assertEqual(db.applications()[0]["status"], "Applied")
            db.close()


if __name__ == "__main__":
    unittest.main()
