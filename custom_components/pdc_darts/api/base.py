"""Abstract data provider.

The coordinator only talks to this interface, so another source of darts data
can be added by implementing it in a new module, without touching entities,
events or the Lovelace card.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import MatchDetail, PlayerProfile, Snapshot


class DartsDataProvider(ABC):
    """Interface every data provider implements."""

    #: Stable identifier, stored in diagnostics.
    key: str
    #: Human readable name.
    name: str
    #: Attribution text shown on entities.
    attribution: str

    @abstractmethod
    async def async_get_snapshot(self) -> Snapshot:
        """Return live matches, today's results and today's schedule.

        Raises a subclass of ``PdcDartsError`` on failure.
        """

    @abstractmethod
    async def async_get_match_detail(self, match_id: str) -> MatchDetail:
        """Return visit-level detail of a match.

        Raises a subclass of ``PdcDartsError`` on failure.
        """

    async def async_get_players(self) -> list[PlayerProfile]:
        """Return the provider's player directory (optional).

        Providers without a directory return an empty list. Raises a subclass
        of ``PdcDartsError`` on failure.
        """
        return []

    async def async_get_competitions(self) -> list[str]:
        """Return the names of the competitions the provider covers (optional).

        Providers without such a list return an empty list. Raises a subclass
        of ``PdcDartsError`` on failure.
        """
        return []
