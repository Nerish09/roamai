class DestinationNotFound(Exception):
    """The geocoder found no match for the destination."""


class ServiceUnavailable(Exception):
    """An outside API timed out or returned an error."""
