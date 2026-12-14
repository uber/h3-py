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


def test_numpy_polygon_loops():
    np = pytest.importorskip('numpy')
    outer = [(0, 0), (0, 4), (4, 4), (4, 0)]
    hole = [(1, 1), (1, 2), (2, 1)]
    poly = h3.LatLngPoly(np.array(outer), np.array(hole + [hole[0]]))
    expected = h3.LatLngPoly(outer, hole)

    assert poly.__geo_interface__ == expected.__geo_interface__
    assert poly.loopcode == expected.loopcode
    assert set(h3.polygon_to_cells(poly, 4)) == set(h3.polygon_to_cells(expected, 4))


def test_closed_loop_with_too_few_points():
    # a closed loop of 3 points only has 2 distinct points once the
    # repeated closing point is removed
    a, b = (37.68, -122.54), (37.82, -122.34)
    outer = [(37.68, -122.54), (37.68, -122.34), (37.82, -122.34)]

    with pytest.raises(ValueError, match='at least 3 points'):
        h3.LatLngPoly([a, b, a])

    with pytest.raises(ValueError, match='at least 3 points'):
        h3.LatLngPoly(outer, [a, b, a])
