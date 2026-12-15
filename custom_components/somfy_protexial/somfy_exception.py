class SomfyException(Exception):
    def __init__(self, message=None) -> None:
        self.message = message
        super().__init__(message)


class SomfyAuthError(SomfyException):
    """Invalid credentials or authentication lockout; never retry automatically."""


class SomfyHttpError(SomfyException):
    """HTTP response error retaining its status code for safe recovery decisions."""

    def __init__(self, message: str, status: int) -> None:
        self.status = status
        super().__init__(message)
