import re

from src.config.settings import FILE_PATTERN


def test_valid_filenames():
    pattern = re.compile(FILE_PATTERN)

    assert pattern.match("test_1.txt")
    assert pattern.match("test_42.txt")


def test_invalid_filenames():
    pattern = re.compile(FILE_PATTERN)

    assert not pattern.match("test.txt")
    assert not pattern.match("test_abc.txt")
    assert not pattern.match("my_test_1.txt")
