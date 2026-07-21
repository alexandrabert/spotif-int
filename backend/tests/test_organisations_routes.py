import unittest
from fastapi.routing import APIRoute

from backend.api.organisations import router


class OrganisationRoutesTest(unittest.TestCase):
    def test_all_org_route_is_registered_before_dynamic_id_route(self) -> None:
        routes = [route.path for route in router.routes if isinstance(route, APIRoute)]

        self.assertIn("/all-org", routes)
        self.assertIn("/{org_id}", routes)
        self.assertLess(routes.index("/all-org"), routes.index("/{org_id}"))


if __name__ == "__main__":
    unittest.main()
