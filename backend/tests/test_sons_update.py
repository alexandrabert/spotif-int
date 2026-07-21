import unittest

from backend.api.sons import _coerce_status
from backend.models.models import StatutMusique


class SonsUpdateTest(unittest.TestCase):
    def test_coerce_status_maps_admin_values(self) -> None:
        self.assertEqual(_coerce_status("masquee"), StatutMusique.MASQUEE)
        self.assertEqual(_coerce_status("validee"), StatutMusique.VALIDEE)
        self.assertIsNone(_coerce_status(None))


if __name__ == "__main__":
    unittest.main()
