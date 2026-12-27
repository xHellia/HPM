import unittest
from core.contracts import Candidate, ProjectRef, State, resolve, may_create

class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.a = ProjectRef("linear", "w", "a")
        self.b = ProjectRef("linear", "w", "b")
    def test_match(self):
        self.assertEqual(resolve("42", [Candidate(self.a, "42")]).ref, self.a)
    def test_duplicates(self):
        self.assertEqual(resolve("42", [Candidate(self.a, "42"), Candidate(self.b, "42")]).state, State.AMBIGUOUS)
    def test_conflict(self):
        self.assertEqual(resolve("42", [Candidate(self.a, "43")], self.a).state, State.CONFLICT)
    def test_incomplete(self):
        self.assertFalse(may_create(resolve("42", [], complete=False), approved=True, writable=True))
    def test_create_requires_approval(self):
        r = resolve("42", [])
        self.assertFalse(may_create(r, approved=False, writable=True))
        self.assertTrue(may_create(r, approved=True, writable=True))
    def test_repeat(self):
        self.assertFalse(may_create(resolve("42", [Candidate(self.a, "42")], self.a), approved=True, writable=True))

if __name__ == "__main__":
    unittest.main()
