from dataclasses import dataclass
from datetime import date
from typing import Optional
import re

@dataclass
class LibraryBook:
    """Represents a library book with due date information."""
    title: str
    author: str
    due_date: date
    isbn: Optional[str] = None
    barcode: Optional[str] = None
    image_url: Optional[str] = ""
    renewable: bool = True
    renewal_count: int = 0
    fine_amount: float = 0.0
    library_name: Optional[str] = None

    def to_dict(self) -> dict:
        """Serialise for the on-disk cache."""
        return {
            "title": self.title,
            "author": self.author,
            "due_date": self.due_date.isoformat(),
            "isbn": self.isbn,
            "barcode": self.barcode,
            "image_url": self.image_url,
            "renewable": self.renewable,
            "renewal_count": self.renewal_count,
            "fine_amount": self.fine_amount,
            "library_name": self.library_name,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "LibraryBook":
        """Rebuild from the on-disk cache."""
        return cls(
            title=data.get("title", "Unknown Title"),
            author=data.get("author", "Unknown"),
            due_date=date.fromisoformat(data["due_date"]),
            isbn=data.get("isbn"),
            barcode=data.get("barcode"),
            image_url=data.get("image_url", ""),
            renewable=data.get("renewable", True),
            renewal_count=data.get("renewal_count", 0),
            fine_amount=data.get("fine_amount", 0.0),
            library_name=data.get("library_name"),
        )
    
    def __post_init__(self):
        """Clean up title and author after initialization."""
        # Remove trailing whitespace and special characters from title
        if self.title:
            self.title = re.sub(r'[\s/]+$', '', self.title.strip())
        
        # Also clean up author for consistency
        if self.author:
            self.author = re.sub(r'[\s/]+$', '', self.author.strip())
    
    def __str__(self) -> str:
        """String representation of the book."""
        return f"{self.title} by {self.author} (Due: {self.due_date})"
    
    @property
    def is_overdue(self) -> bool:
        """Check if the book is overdue."""
        from datetime import date
        return self.due_date < date.today()
    
    @property
    def days_until_due(self) -> int:
        """Get number of days until due (negative if overdue)."""
        from datetime import date
        return (self.due_date - date.today()).days