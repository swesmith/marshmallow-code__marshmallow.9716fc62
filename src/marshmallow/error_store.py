"""Utilities for storing collections of error messages.

.. warning::

    This module is treated as private API.
    Users should not need to use this module directly.
"""

from marshmallow.exceptions import SCHEMA


class ErrorStore:
    def __init__(self):
        #: Dictionary of errors stored during serialization
        self.errors = {}

    def store_error(self, messages, field_name=SCHEMA, index=None):
        # field error  -> store/merge error messages under field name key
        # schema error -> if string or list, store/merge under _schema key
        #              -> if dict, store/merge with other top-level keys
        if field_name != SCHEMA or not isinstance(messages, dict):
            messages = {field_name: messages}
        if index is not None:
            messages = {index: messages}
        self.errors = merge_errors(self.errors, messages)


def merge_errors(errors1, errors2):
    """Deeply merge two error messages.

    The format of ``errors1`` and ``errors2`` matches the ``message``
    parameter of :exc:`marshmallow.exceptions.ValidationError`.
    """
    if not errors1:
        return errors2
    if not errors2:
        return errors1
    
    errors = errors1.copy()
    for key, value in errors2.items():
        if key in errors:
            if isinstance(errors[key], dict) and isinstance(value, dict):
                # If both are dictionaries, recursively merge them
                errors[key] = merge_errors(errors[key], value)
            elif isinstance(errors[key], list) and isinstance(value, list):
                # If both are lists, concatenate them
                errors[key] = errors[key] + value
            elif isinstance(errors[key], list):
                # If errors1[key] is a list, append value to it
                errors[key].append(value)
            elif isinstance(value, list):
                # If errors2[key] is a list, prepend errors1[key] to it
                errors[key] = [errors[key]] + value
            else:
                # If both are scalar values, convert to list
                errors[key] = [errors[key], value]
        else:
            # Key doesn't exist in errors1, just add it
            errors[key] = value
    
    return errors