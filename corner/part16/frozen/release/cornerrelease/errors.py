"""Outcome classes, one per documented exit code."""


class ReleaseError(Exception):
    code = 1
    result = "fail"

    def __init__(self, message, *, detail=None, next=None):
        super().__init__(message)
        self.detail = list(detail or [])
        self.next = list(next or [])


class CheckFailed(ReleaseError):
    code = 1
    result = "fail"


class UsageError(ReleaseError):
    code = 2
    result = "error"


class GuardError(ReleaseError):
    code = 3
    result = "refused"


class EnvironmentError_(ReleaseError):
    code = 4
    result = "error"


class GuidesStop(ReleaseError):
    code = 10
    result = "guides"

    def __init__(self, message, *, detail=None, next=None):
        super().__init__(message, detail=detail, next=next)
