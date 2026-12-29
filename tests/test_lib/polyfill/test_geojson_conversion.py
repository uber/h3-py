import h3
import pytest


OUTER = [(-122.54, 37.68), (-122.34, 37.68), (-122.34, 37.82), (-122.54, 37.82)]
HOLE = [(-122.51, 37.76), (-122.44, 37.76), (-122.51, 37.81)]


def _ring(points, dimensions, closed, container):
    points = [container((*point, *range(dimensions - 2))) for point in points]
    return points + [points[0]] if closed else points


@pytest.mark.parametrize('dimensions', [2, 3, 4])
@pytest.mark.parametrize('closed', [False, True])
@pytest.mark.parametrize('container', [list, tuple])
def test_geojson_polygon_coordinate_conversion(dimensions, closed, container):
    geo = {
        'type': 'Polygon',
        'coordinates': [
            _ring(OUTER, dimensions, closed, container),
            _ring(HOLE, dimensions, closed, container),
        ],
    }
    expected = h3.LatLngPoly(
        [(lat, lng) for lng, lat in OUTER],
        tuple((lat, lng) for lng, lat in HOLE),
    )
    actual = h3.geo_to_h3shape(geo)
    assert actual.outer == expected.outer
    assert actual.holes == expected.holes
    assert actual.__geo_interface__ == expected.__geo_interface__
    assert set(h3.geo_to_cells(geo, 7)) == set(h3.h3shape_to_cells(expected, 7))


def test_geojson_multipolygon_iterator_rings_and_points():
    other = [(lng + 1, lat) for lng, lat in OUTER]
    geo = {
        'type': 'MultiPolygon',
        'coordinates': [
            [(iter((*point, 10)) for point in OUTER)],
            [(iter(point) for point in other), (iter(point) for point in [
                (lng + 1, lat) for lng, lat in HOLE
            ])],
        ],
    }
    expected = h3.LatLngMultiPoly(
        h3.LatLngPoly([(lat, lng) for lng, lat in OUTER]),
        h3.LatLngPoly(
            [(lat, lng) for lng, lat in other],
            [(lat, lng + 1) for lng, lat in HOLE],
        ),
    )
    assert h3.geo_to_h3shape(geo).__geo_interface__ == expected.__geo_interface__


@pytest.mark.parametrize('point', [(), (1,)])
def test_geojson_rejects_points_with_fewer_than_two_coordinates(point):
    with pytest.raises(ValueError):
        h3.geo_to_h3shape({'type': 'Polygon', 'coordinates': [[point]]})


def test_geojson_empty_polygon():
    assert h3.geo_to_h3shape({'type': 'Polygon', 'coordinates': []}).outer == ()
