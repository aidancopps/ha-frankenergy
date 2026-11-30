"""Tests for Frank Energy credential validation."""

import unittest
from unittest.mock import AsyncMock, patch

from custom_components.frankenergy.api import FrankEnergyAuthenticationError
from custom_components.frankenergy.config_flow import _async_validate_credentials


class FrankEnergyConfigFlowTests(unittest.IsolatedAsyncioTestCase):
    """Verify config-flow authentication error handling."""

    async def test_invalid_credentials_are_reported_as_auth_errors(self):
        """Map provider credential rejection to the form's invalid-auth error."""
        with patch(
            "custom_components.frankenergy.config_flow.FrankEnergyApi"
        ) as api_class:
            api_class.return_value.get_refresh_token = AsyncMock(
                side_effect=FrankEnergyAuthenticationError("rejected")
            )
            result = await _async_validate_credentials(
                "user@example.com", "wrong-password"
            )

        self.assertEqual(result, "invalid_auth")


if __name__ == "__main__":
    unittest.main()
