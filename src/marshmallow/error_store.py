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
        """Store validation errors for a field.
    
        Args:
            messages: The error messages to store.
            field_name: The field to store the error under. Default is SCHEMA,
                which indicates that the error should be stored as a schema-level error.
            index: Optional index to store the error at when the field is a collection.
                If provided, the error will be stored at errors[field_name][index].
        """
        if index is not None:
            field_error = self.errors.get(field_name, {})
            if not isinstance(field_error, dict):
                field_error = {SCHEMA: field_error}
            index_error = field_error.get(index, [])
            field_error[index] = merge_errors(index_error, messages)
            self.errors[field_name] = field_error
        else:
            if field_name in self.errors:
                self.errors[field_name] = merge_errors(self.errors[field_name], messages)
            else:
                self.errors[field_name] = messages

def merge_errors(errors1, errors2):
    """Deeply merge two error messages.

    The format of ``errors1`` and ``errors2`` matches the ``message``
    parameter of :exc:`marshmallow.exceptions.ValidationError`.
    """
    if not errors1:
        return errors2
    if not errors2:
        return errors1
    if isinstance(errors1, list):
        if isinstance(errors2, list):
            return errors1 + errors2
        if isinstance(errors2, dict):
            return dict(errors2, **{SCHEMA: merge_errors(errors1, errors2.get(SCHEMA))})
        return errors1 + [errors2]
    if isinstance(errors1, dict):
        if isinstance(errors2, list):
            return dict(errors1, **{SCHEMA: merge_errors(errors1.get(SCHEMA), errors2)})
        if isinstance(errors2, dict):
            errors = dict(errors1)
            for key, val in errors2.items():
                if key in errors:
                    errors[key] = merge_errors(errors[key], val)
                else:
                    errors[key] = val
            return errors
        return dict(errors1, **{SCHEMA: merge_errors(errors1.get(SCHEMA), errors2)})
    if isinstance(errors2, list):
        return [errors1] + errors2
    if isinstance(errors2, dict):
        return dict(errors2, **{SCHEMA: merge_errors(errors1, errors2.get(SCHEMA))})
    return [errors1, errors2]
