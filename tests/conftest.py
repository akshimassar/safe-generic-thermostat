"""Fixtures for the Safe Generic Thermostat tests."""

# Import this repository's custom_components first: the test Home Assistant puts its
# own config directory, which has a custom_components package too, first on sys.path.
import custom_components  # noqa: F401
import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load the component from custom_components."""
    return


@pytest.fixture
def expected_lingering_timers() -> bool:
    """Allow the 60 s sensor error startup grace timer, still pending at teardown."""
    return True
