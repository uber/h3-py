from array import array

from ... import _cy

_in_scalar = _cy.str_to_int
_out_scalar = _cy.int_to_str


def _in_collection(cells):
    # Decode directly into an unsigned 64-bit buffer instead of materializing
    # a list of Python integers and copying it into a second allocation.
    return array('Q', map(_cy.str_to_int, cells))


def _out_collection(mv):
    return list(_cy.int_to_str(h) for h in mv)
