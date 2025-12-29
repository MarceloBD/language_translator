"""Result pattern for explicit error handling."""

from dataclasses import dataclass
from typing import TypeVar, Union, Generic
from ...domain.exceptions import DomainException


T = TypeVar('T')
E = TypeVar('E', bound=DomainException)


@dataclass
class Success(Generic[T]):
    """Successful result with value."""
    value: T
    is_success: bool = True
    is_failure: bool = False


@dataclass
class Failure(Generic[E]):
    """Failed result with error."""
    error: E
    is_success: bool = False
    is_failure: bool = True


# Result type is a union of Success or Failure
Result = Union[Success[T], Failure[E]]

