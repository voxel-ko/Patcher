class PatcherError(Exception):
    pass

class InjectionError(PatcherError):
    """Error raised when a patch cannot be injected onto a function"""
    pass

class OverwrittenError(PatcherError):
    """Error raised when a function cannot be overwritten"""
    pass

class RedirectionError(PatcherError):
    """Error raised when a function call cannot be redirected"""
    pass