
class InvalidTlds(Exception):
    """
    An Exception for invalid TLDS
    """
    def __init__(self, message: str) -> None:
        super().__init__(message)


class InvalidDomain(Exception):
    """
    An Exception for invalid Domains
    """
    def __init__(self, message: str) -> None:
        super().__init__(message)
