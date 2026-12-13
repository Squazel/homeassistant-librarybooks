"""Tests for the library books calendar entity."""
from datetime import datetime, timezone
import sys
from types import ModuleType, SimpleNamespace


try:
    import homeassistant  # noqa: F401
except ImportError:
    homeassistant = ModuleType("homeassistant")
    homeassistant_components = ModuleType("homeassistant.components")
    homeassistant_calendar = ModuleType("homeassistant.components.calendar")
    homeassistant_config_entries = ModuleType("homeassistant.config_entries")
    homeassistant_const = ModuleType("homeassistant.const")
    homeassistant_core = ModuleType("homeassistant.core")
    homeassistant_helpers = ModuleType("homeassistant.helpers")
    homeassistant_entity_platform = ModuleType("homeassistant.helpers.entity_platform")
    homeassistant_storage = ModuleType("homeassistant.helpers.storage")
    homeassistant_coordinator = ModuleType(
        "homeassistant.helpers.update_coordinator"
    )
    homeassistant_util = ModuleType("homeassistant.util")
    homeassistant_dt = ModuleType("homeassistant.util.dt")

    class CalendarEntity:
        """Minimal stand-in for Home Assistant's calendar entity."""

    class CalendarEvent:
        """Minimal stand-in for Home Assistant's calendar event."""

        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    class DataUpdateCoordinator:
        """Minimal stand-in for Home Assistant's coordinator."""

        def __init__(self, hass, logger, **kwargs):
            self.data = None
            self.last_update_success = True

    class CoordinatorEntity:
        """Minimal stand-in for Home Assistant's coordinator entity."""

        def __init__(self, coordinator):
            self._coordinator_initialized_with = coordinator
            self.coordinator = coordinator

    class UpdateFailed(Exception):
        """Minimal stand-in for Home Assistant's update error."""

    class Platform:
        """Minimal stand-in for Home Assistant platform enum."""

        CALENDAR = "calendar"
        SENSOR = "sensor"

    homeassistant_calendar.CalendarEntity = CalendarEntity
    homeassistant_calendar.CalendarEvent = CalendarEvent
    homeassistant_config_entries.ConfigEntry = object
    homeassistant_const.Platform = Platform
    homeassistant_core.HomeAssistant = object
    homeassistant_entity_platform.AddEntitiesCallback = object
    homeassistant_storage.Store = object
    homeassistant_coordinator.DataUpdateCoordinator = DataUpdateCoordinator
    homeassistant_coordinator.CoordinatorEntity = CoordinatorEntity
    homeassistant_coordinator.UpdateFailed = UpdateFailed
    homeassistant_dt.now = lambda: datetime.now(timezone.utc)
    homeassistant_dt.parse_datetime = datetime.fromisoformat
    homeassistant_dt.utcnow = lambda: datetime.now(timezone.utc)
    homeassistant_util.dt = homeassistant_dt

    sys.modules.update(
        {
            "homeassistant": homeassistant,
            "homeassistant.components": homeassistant_components,
            "homeassistant.components.calendar": homeassistant_calendar,
            "homeassistant.config_entries": homeassistant_config_entries,
            "homeassistant.const": homeassistant_const,
            "homeassistant.core": homeassistant_core,
            "homeassistant.helpers": homeassistant_helpers,
            "homeassistant.helpers.entity_platform": homeassistant_entity_platform,
            "homeassistant.helpers.storage": homeassistant_storage,
            "homeassistant.helpers.update_coordinator": homeassistant_coordinator,
            "homeassistant.util": homeassistant_util,
            "homeassistant.util.dt": homeassistant_dt,
        }
    )

from homeassistant.helpers.update_coordinator import CoordinatorEntity

from custom_components.library_books.calendar import LibraryBooksCalendar


def test_calendar_inherits_coordinator_entity():
    """Calendar entity should inherit coordinator behavior for updates."""
    assert issubclass(LibraryBooksCalendar, CoordinatorEntity)


def test_calendar_initializes_coordinator_entity():
    """Calendar constructor should initialize CoordinatorEntity."""
    coordinator = SimpleNamespace(
        data=[],
        last_fetched=None,
        last_update_success=True,
    )
    calendar = LibraryBooksCalendar(coordinator, "entry-id", "My Library")

    assert calendar._coordinator_initialized_with is coordinator
    assert calendar.coordinator is coordinator
