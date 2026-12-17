"""Exception classes mapped to the corner CLI exit codes."""


class CornerError(Exception):
    code = 1
    token = "fail"

    def __init__(self, message, next_hint=None):
        super().__init__(message)
        self.next_hint = next_hint


class FailError(CornerError):
    code = 1
    token = "fail"


class UsageError(CornerError):
    code = 2
    token = "error"


class RefusedError(CornerError):
    code = 3
    token = "refused"


class EnvError(CornerError):
    code = 4
    token = "error"
