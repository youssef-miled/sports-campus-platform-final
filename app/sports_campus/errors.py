class BusinessError(Exception):
    """Raised by a service when a business rule is broken.
    The message is shown to the user, e.g. "Slot already taken"."""