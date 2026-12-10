from abc import ABC, abstractmethod


class OrderObserver(ABC):
    """Observer interface (Observer pattern). The subject is Order."""

    @abstractmethod
    def update(self, order):
        """Called by Order.notify() each time the order changes."""
        pass