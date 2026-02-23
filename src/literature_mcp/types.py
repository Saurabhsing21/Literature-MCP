"""Shared package types."""

from enum import Enum


class TransportType(str, Enum):
    STDIO = "stdio"
    HTTP = "http"


class SortOrder(str, Enum):
    RELEVANCE = "RELEVANCE"
    CITED_DESC = "CITED desc"
    DATE_DESC = "FIRST_PDATE_D desc"
