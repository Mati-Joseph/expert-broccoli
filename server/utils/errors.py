# server/utils/errors.py


class APIError(Exception):
    """Base class for all API errors."""

    def __init__(self, message, status_code):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFound(APIError):
    def __init__(self, message="Resource not found"):
        super().__init__(message, 404)


class BadRequest(APIError):
    def __init__(self, message="Bad request"):
        super().__init__(message, 400)


class Unauthorized(APIError):
    def __init__(self, message="Unauthorized"):
        super().__init__(message, 401)


class Conflict(APIError):
    def __init__(self, message="Conflict"):
        super().__init__(message, 409)
