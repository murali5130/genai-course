import time
from typing import Any
import requests

# retry status codes for HTTP Requests
RETRY_STATUS = {429, 500, 502, 503, 504}

class API_Error(Exception):
    
    def __init__(self, message, status_code):
        super().__init__(message)
        self.status_code = status_code
        
def _wait_time(response, attempt, backoff):
    retry_after = response.headers.get("Retry-After")
    if retry_after is not None and retry_after.isdigit():
        return float(retry_after)
    # Header ledu: exponential backoff (0.5s, 1s, 2s, ...)
    return backoff * (2 ** attempt)

def request_json(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    params: dict[str, Any] | None = None,
    json_body: dict[str, Any] | None = None,
    timeout: float = 10.0,
    max_retries: int = 3,
    backoff: float = 1.0 
):
    """Send an HTTP request and return the parsed JSON. Raise ApiError on failure."""
    last_error = 'unknown error'
    last_status: int | None = None
    
    for attempt in range(max_retries + 1):
        response: requests.Response | None = None
        try:
            response = requests.request(
                method,
                url,
                headers = headers,
                params = params,
                json = json_body,
                timeout = timeout
            )
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_error = f'Network error: {type(e).__name__}'
            last_status = None
        except requests.exceptions.RequestException as e:
            raise API_Error(f'Request Failed: {type(e).__name__}') from e
        
        else:
            if response.status_code < 400:
                try:
                    return response.json()
                except ValueError as e:
                    raise API_Error(
                        f'Server said SUCCESS but returned invalid JSON',
                        response.status_code
                    ) from e
            last_error = f'HTTP {response.status_code} {response.text[:200]}'
            last_status = response.status_code
            if response.status_code not in RETRY_STATUS:
                raise API_Error(last_error, last_status)
            
        if attempt < max_retries:
            time.sleep(_wait_time(response, attempt, backoff))
            
            
    raise API_Error(
        f"Gave up after {max_retries + 1} attempts. Last problem: {last_error}", 
        last_status
    )
    