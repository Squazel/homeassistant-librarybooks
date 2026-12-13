"""The Library Books integration."""
from datetime import timedelta
import logging

_LOGGER = logging.getLogger(__name__)

# Try importing Home Assistant components, but don't fail if they're not available
# This keeps your tests working while still supporting Home Assistant integration
try:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.const import Platform
    from homeassistant.helpers.storage import Store

    from .models import LibraryBook
    
    PLATFORMS = [Platform.CALENDAR, Platform.SENSOR]
    
    async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
        """Set up Library Books from a config entry."""
        from .coordinator import LibraryBooksCoordinator
        from .scrapers.libero_scraper import LiberoLibraryScraper
        from .const import DOMAIN, CONF_LIBRARY_TYPE, CONF_LIBRARY_URL, CONF_USERNAME, CONF_PASSWORD, CONF_NAME
        
        # Get configuration
        library_type = entry.data[CONF_LIBRARY_TYPE]
        library_url = entry.data[CONF_LIBRARY_URL]
        username = entry.data[CONF_USERNAME]
        password = entry.data[CONF_PASSWORD]
        name = entry.data[CONF_NAME]
        
        # Create appropriate scraper
        if library_type == "libero":
            scraper = LiberoLibraryScraper(library_url, username, password)
        else:
            return False

        store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        cached = await store.async_load() or {}
        cached_books: list[LibraryBook] = []
        for item in cached.get("books", []):
            try:
                cached_books.append(LibraryBook.from_dict(item))
            except (KeyError, TypeError, ValueError):
                _LOGGER.warning(
                    "Discarding invalid cached library book entry: %s", item
                )
                break

        coordinator = LibraryBooksCoordinator(
            hass,
            scraper,
            name=f"Library Books - {name}",
            store=store,
            initial_books=cached_books,
            initial_fetched=cached.get("fetched_at"),
            update_interval=timedelta(hours=6),
        )
        hass.data.setdefault(DOMAIN, {})
        hass.data[DOMAIN][entry.entry_id] = coordinator

        await hass.config_entries.async_forward_entry_setups(
            entry, ["sensor", "calendar"]
        )

        entry.async_create_background_task(
            hass, coordinator.async_refresh(), f"library_books refresh {name}"
        )
        return True
    
    async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
        """Unload a config entry."""
        unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
        if unload_ok:
            coordinator = hass.data[DOMAIN][entry.entry_id]
            await coordinator.scraper.logout()
            hass.data[DOMAIN].pop(entry.entry_id)
        return unload_ok
        
except ImportError:
    # When running tests without Home Assistant installed, these functions won't be available
    # This prevents tests from breaking
    pass

# Constants that don't depend on Home Assistant
DOMAIN = "library_books"