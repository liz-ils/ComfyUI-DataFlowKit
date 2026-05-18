import os

import pytest

from core.parsers import (
    cast_all,
    cast_row,
    cast_value,
    detect_format,
    parse_file,
    split_batches,
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


class TestDetectFormat:
    def test_detect_csv_by_extension(self):
        assert detect_format("test.csv") == "csv"

    def test_detect_json_by_extension(self):
        assert detect_format("test.json") == "json"

    def test_detect_yaml_by_extension(self):
        assert detect_format("test.yaml") == "yaml"
        assert detect_format("test.yml") == "yaml"

    def test_detect_json_by_content(self):
        assert detect_format("unknown", "[1, 2]") == "json"
        assert detect_format("unknown", '{"key": "val"}') == "json"

    def test_detect_yaml_by_content(self):
        assert detect_format("unknown", "key: value") == "yaml"

    def test_detect_csv_by_content(self):
        assert detect_format("unknown", "a,b,c") == "csv"

    def test_unknown_format_raises(self):
        with pytest.raises(ValueError):
            detect_format("unknown.xyz")


class TestParseFile:
    def test_parse_csv(self):
        path = os.path.join(DATA_DIR, "sample.csv")
        data = parse_file(path)
        assert len(data) == 3
        assert data[0]["prompt"] == "A cat in the garden"

    def test_parse_json(self):
        path = os.path.join(DATA_DIR, "sample.json")
        data = parse_file(path)
        assert len(data) == 3
        assert data[0]["prompt"] == "A cat in the garden"

    def test_parse_yaml(self):
        path = os.path.join(DATA_DIR, "sample.yaml")
        data = parse_file(path)
        assert len(data) == 3
        assert data[0]["prompt"] == "A cat in the garden"

    def test_parse_with_explicit_format(self):
        path = os.path.join(DATA_DIR, "sample.csv")
        data = parse_file(path, format_type="csv")
        assert len(data) == 3


class TestCastValue:
    def test_int_string(self):
        assert cast_value("100") == 100
        assert isinstance(cast_value("100"), int)

    def test_float_string(self):
        assert cast_value("7.5") == 7.5
        assert isinstance(cast_value("7.5"), float)

    def test_bool_true(self):
        assert cast_value("true") is True
        assert cast_value("True") is True
        assert cast_value("TRUE") is True

    def test_bool_false(self):
        assert cast_value("false") is False
        assert cast_value("False") is False

    def test_none_string(self):
        assert cast_value("none") is None
        assert cast_value("null") is None

    def test_non_string_passthrough(self):
        assert cast_value(42) == 42
        assert cast_value(7.5) == 7.5
        assert cast_value(True) is True

    def test_plain_string(self):
        assert cast_value("hello") == "hello"


class TestCastRow:
    def test_cast_row(self):
        row = {"seed": "42", "cfg": "7.5", "prompt": "test"}
        result = cast_row(row)
        assert result["seed"] == 42
        assert result["cfg"] == 7.5
        assert result["prompt"] == "test"


class TestCastAll:
    def test_cast_all(self):
        data = [{"a": "1", "b": "2.5"}, {"a": "3", "b": "false"}]
        result = cast_all(data)
        assert result[0]["a"] == 1
        assert result[0]["b"] == 2.5
        assert result[1]["b"] is False


class TestSplitBatches:
    def test_split_even(self):
        data = [1, 2, 3, 4]
        result = split_batches(data, 2)
        assert result == [[1, 2], [3, 4]]

    def test_split_uneven(self):
        data = [1, 2, 3, 4, 5]
        result = split_batches(data, 2)
        assert result == [[1, 2], [3, 4], [5]]

    def test_batch_larger_than_data(self):
        data = [1, 2]
        result = split_batches(data, 10)
        assert result == [[1, 2]]

    def test_zero_batch_size_raises(self):
        with pytest.raises(ValueError):
            split_batches([1], 0)
