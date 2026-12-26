import httpx


def get_http_client():
    with httpx.Client() as client:
        yield client
