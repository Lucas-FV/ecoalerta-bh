import sys


def test_pacote_importa_no_python_312():
    import ecoalerta

    assert ecoalerta.__doc__
    assert sys.version_info[:2] == (3, 12)
