import pytest
from h3.api import basic_str as h3


PARENT = '8828308281fffff'
RES = 9
CHILDREN = h3.cell_to_children(PARENT, RES)


class CellString(str):
    pass


@pytest.mark.parametrize('collection', [list, tuple, set, iter])
def test_basic_str_collection_apis(collection):
    assert h3.compact_cells(collection(CHILDREN)) == [PARENT]
    assert set(h3.uncompact_cells(collection([PARENT]), RES)) == set(CHILDREN)

    actual = h3.cells_to_h3shape(collection(CHILDREN))
    assert set(h3.h3shape_to_cells(actual, RES)) == set(CHILDREN)


@pytest.mark.parametrize('collection', [list, tuple, set, iter])
def test_basic_str_empty_collections(collection):
    assert h3.compact_cells(collection([])) == []
    assert h3.uncompact_cells(collection([]), RES) == []
    assert len(h3.cells_to_h3shape(collection([]))) == 0


def test_basic_str_cell_subclasses_and_one_shot_generator():
    assert h3.compact_cells(CellString(cell) for cell in CHILDREN) == [PARENT]


@pytest.mark.parametrize(
    'bad_cell, error',
    [('not-hex', ValueError), ('-1', OverflowError),
     ('10000000000000000', OverflowError), (None, TypeError)],
)
def test_basic_str_rejects_bad_collection_cells(bad_cell, error):
    with pytest.raises(error):
        h3.compact_cells(cell for cell in [CHILDREN[0], bad_cell])
