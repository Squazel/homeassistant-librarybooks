"""Test the library books data coordinator."""
from datetime import date, datetime, timezone
import sys
from types import ModuleType
from unittest.mock import AsyncMock, Mock

import pytest


try:
    import homeassistant  # noqa: F401
except ImportError:
    homeassistant = ModuleType("homeassistant")
    homeassistant_core = ModuleType("homeassistant.core")
    homeassistant_core.HomeAssistant = object
    homeassistant_helpers = ModuleType("homeassistant.helpers")
    homeassistant_storage = ModuleType("homeassistant.helpers.storage")
    homeassistant_storage.Store = object
    homeassistant_coordinator = ModuleType(
        "homeassistant.helpers.update_coordinator"
    )
    homeassistant_util = ModuleType("homeassistant.util")
    homeassistant_dt = ModuleType("homeassistant.util.dt")

    class DataUpdateCoordinator:
        """Minimal stand-in for Home Assistant's coordinator."""

        def __init__(self, hass, logger, **kwargs):
            self.data = None
            self.last_update_success = True

    class UpdateFailed(Exception):
        """Minimal stand-in for Home Assistant's update error."""

    homeassistant_coordinator.DataUpdateCoordinator = DataUpdateCoordinator
    homeassistant_coordinator.UpdateFailed = UpdateFailed
    homeassistant_dt.parse_datetime = datetime.fromisoformat
    homeassistant_dt.utcnow = lambda: datetime.now(timezone.utc)
    homeassistant_util.dt = homeassistant_dt

    sys.modules.update(
        {
            "homeassistant": homeassistant,
            "homeassistant.core": homeassistant_core,
            "homeassistant.helpers": homeassistant_helpers,
            "homeassistant.helpers.storage": homeassistant_storage,
            "homeassistant.helpers.update_coordinator": homeassistant_coordinator,
            "homeassistant.util": homeassistant_util,
            "homeassistant.util.dt": homeassistant_dt,
        }
    )

from homeassistant.helpers.update_coordinator import UpdateFailed

from custom_components.library_books.coordinator import LibraryBooksCoordinator
from custom_components.library_books.models import LibraryBook


class MemoryStore:
    """In-memory stand-in for Home Assistant storage."""

    def __init__(self):
        self.data = None

    async def async_save(self, data):
        """Save data in memory."""
        self.data = data


@pytest.mark.asyncio
async def test_initial_books_are_available_before_refresh():
    """Cached books are available as soon as the coordinator is created."""
    scraper = Mock()
    initial_books = [
        LibraryBook("Cached Book", "Cached Author", date(2025, 7, 1))
    ]

    coordinator = LibraryBooksCoordinator(
        Mock(),
        scraper,
        name="Test Library",
        store=MemoryStore(),
        initial_books=initial_books,
        initial_fetched="2025-06-30T12:00:00+00:00",
    )

    assert coordinator.data is initial_books
    assert coordinator.last_fetched == datetime(
        2025, 6, 30, 12, 0, tzinfo=timezone.utc
    )
    scraper.get_books_with_retry.assert_not_called()


@pytest.mark.asyncio
async def test_successful_update_is_cached():
    """A successful fetch replaces data and writes the cache."""
    book = LibraryBook("New Book", "New Author", date(2025, 7, 2))
    scraper = Mock()
    scraper.get_books_with_retry = AsyncMock(return_value=[book])
    store = MemoryStore()
    coordinator = LibraryBooksCoordinator(
        Mock(), scraper, name="Test Library", store=store
    )

    result = await coordinator._async_update_data()

    assert result == [book]
    assert book.library_name == "Test Library"
    assert set(store.data) == {"fetched_at", "books"}
    assert store.data["books"] == [book.to_dict()]
    assert store.data["fetched_at"] == coordinator.last_fetched.isoformat()


@pytest.mark.asyncio
async def test_failed_update_leaves_cached_data_untouched():
    """A failed fetch raises UpdateFailed without replacing cached data."""
    initial_books = [
        LibraryBook("Cached Book", "Cached Author", date(2025, 7, 1))
    ]
    scraper = Mock()
    scraper.get_books_with_retry = AsyncMock(side_effect=RuntimeError("offline"))
    store = MemoryStore()
    coordinator = LibraryBooksCoordinator(
        Mock(),
        scraper,
        name="Test Library",
        store=store,
        initial_books=initial_books,
        initial_fetched="2025-06-30T12:00:00+00:00",
    )
    initial_fetched = coordinator.last_fetched

    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()

    assert coordinator.data is initial_books
    assert coordinator.last_fetched == initial_fetched
    assert store.data is None
