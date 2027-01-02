import h3
import pytest


def test_repr():
    a = '8928308280fffff'
    b = h3.grid_ring(a, 5).pop()

    cells1 = h3.grid_ring(b, 2) + [a]
    cells2 = cells1 + [b]

    mpoly1 = h3.cells_to_h3shape(cells1)
    mpoly2 = h3.cells_to_h3shape(cells2)

    # unfortunately output order is nondeterministic
    mpoly1 = sorted(map(str, mpoly1))
    mpoly2 = sorted(map(str, mpoly2))

    assert mpoly1 == [
        '<LatLngPoly: [30/(18,)]>',
        '<LatLngPoly: [6]>',
    ]

    assert mpoly2 == [
        '<LatLngPoly: [30/(18,)]>',
        '<LatLngPoly: [6]>',
        '<LatLngPoly: [6]>',
    ]


def test_LatLngPoly_len():
    cells = {'8928308280fffff'}

    poly = h3.cells_to_h3shape(cells, tight=True)

    with pytest.raises(NotImplementedError):
        len(poly)


def test_bad_subclass():
    class H3Shoop(h3.H3Shape):
        def __geo_interface__(self):
            return 'foo'

    shoop = H3Shoop()
    shoop.__geo_interface__()

    with pytest.raises(ValueError):
        h3.h3shape_to_cells(shoop, res=9)

    with pytest.raises(ValueError):
        h3.h3shape_to_cells_experimental(shoop, res=9)


def test_closed_loop_with_too_few_points():
    # a closed loop of 3 points only has 2 distinct points once the
    # repeated closing point is removed
    a, b = (37.68, -122.54), (37.82, -122.34)
    outer = [(37.68, -122.54), (37.68, -122.34), (37.82, -122.34)]

    with pytest.raises(ValueError, match='at least 3 points'):
        h3.LatLngPoly([a, b, a])

    with pytest.raises(ValueError, match='at least 3 points'):
        h3.LatLngPoly(outer, [a, b, a])


def test_holes_are_copied():
    outer = [(37.68, -122.54), (37.68, -122.34), (37.82, -122.34)]
    hole = [(37.76, -122.51), (37.76, -122.44), (37.81, -122.51)]
    poly = h3.LatLngPoly(outer, hole)

    # Mutating the caller's lists after construction must not mutate
    # the polygon; this already held for the outer loop, but not holes.
    outer.append((37.82, -122.54))
    hole.append((37.81, -122.44))

    assert len(poly.outer) == 3
    assert poly.holes == (
        ((37.76, -122.51), (37.76, -122.44), (37.81, -122.51)),
    )
