"""Data coordinator for library books integration."""
from datetime import datetime, timedelta
import logging
from typing import List

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .library_scraper import BaseLibraryScraper
from .models import LibraryBook

_LOGGER = logging.getLogger(__name__)

class LibraryBooksCoordinator(DataUpdateCoordinator):
    """Class to manage fetching library books data."""

    def __init__(
        self, 
        hass: HomeAssistant, 
        scraper: BaseLibraryScraper, 
        name: str,
        store: Store,
        initial_books: List[LibraryBook] | None = None,
        initial_fetched: str | None = None,
        update_interval: timedelta = timedelta(hours=6),
    ):
        """Initialize."""
        self.scraper = scraper
        self.library_name = name
        self._store = store
        self.last_fetched: datetime | None = (
            dt_util.parse_datetime(initial_fetched) if initial_fetched else None
        )
        
        super().__init__(
            hass,
            _LOGGER,
            name=f"Library Books {name}",
            update_interval=update_interval,
        )
        if initial_books is not None:
            self.data = initial_books

    async def _async_update_data(self) -> List[LibraryBook]:
        """Fetch data from API."""
        try:
            books = await self.scraper.get_books_with_retry(max_retries=2, force_login=True)
            
            # Add library name to books for multi-library setups
            for book in books:
                book.library_name = self.library_name
            
        except Exception as ex:
            _LOGGER.warning(f"Failed to fetch library books: {ex}")
            raise UpdateFailed(f"Error fetching library books: {ex}") from ex

        self.last_fetched = dt_util.utcnow()
        try:
            await self._store.async_save(
                {
                    "fetched_at": self.last_fetched.isoformat(),
                    "books": [book.to_dict() for book in books],
                }
            )
        except Exception:
            _LOGGER.exception("Could not write the library books cache")
        return books
    
    # Renewal functionality is disabled for now
    # async def renew_book(self, book: LibraryBook) -> bool:
    #    """Renew a library book."""
    #    _LOGGER.warning("Book renewal functionality is not yet implemented")
    #    return False