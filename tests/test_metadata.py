import os
import tempfile

import pytest

from core.metadata import (
    load_metadata,
    parse_generation_parameters,
    save_metadata,
)


SAMPLE_A1111 = """masterpiece, best quality, 1girl, looking at viewer
Negative prompt: lowres, bad anatomy, bad hands
Steps: 20, Sampler: Euler, CFG scale: 7.0, Seed: 42, Size: 512x768, Model: v1-5-pruned-emaonly.safetensors, <lora:detail Tweaker:0.5>"""

SAMPLE_COMFYUI = """{
  "3": {
    "class_type": "KSampler",
    "inputs": {
      "seed": 12345,
      "steps": 30,
      "cfg": 8.0
    }
  }
}"""

SAMPLE_MINIMAL = "Steps: 25, Seed: 99999, CFG scale: 6.5"


class TestParseGenerationParameters:
    def test_a1111_full(self):
        result = parse_generation_parameters(SAMPLE_A1111)
        assert result["prompt"] == "masterpiece, best quality, 1girl, looking at viewer"
        assert result["negative_prompt"] == "lowres, bad anatomy, bad hands"
        assert result["steps"] == 20
        assert result["cfg"] == 7.0
        assert result["seed"] == 42
        assert result["width"] == 512
        assert result["height"] == 768
        assert result["model"] == "v1-5-pruned-emaonly.safetensors"
        assert result["sampler"] == "Euler"
        assert len(result["loras"]) == 1
        assert result["loras"][0]["name"] == "detail Tweaker.safetensors"
        assert result["loras"][0]["weight"] == 0.5

    def test_minimal(self):
        result = parse_generation_parameters(SAMPLE_MINIMAL)
        assert result["steps"] == 25
        assert result["seed"] == 99999
        assert result["cfg"] == 6.5

    def test_empty_string(self):
        result = parse_generation_parameters("")
        assert result == {}

    def test_no_negative_prompt(self):
        result = parse_generation_parameters("Steps: 10, Seed: 1")
        assert "negative_prompt" not in result


class TestSaveAndLoadMetadata:
    @pytest.fixture
    def sample_data(self):
        return [
            {"prompt": "cat", "seed": 1, "steps": 20},
            {"prompt": "dog", "seed": 2, "steps": 25},
        ]

    def test_json_roundtrip(self, sample_data):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            path = f.name
        try:
            save_metadata(sample_data, path, "json")
            loaded = load_metadata(path)
            assert len(loaded) == 2
            assert loaded[0]["prompt"] == "cat"
            assert loaded[1]["seed"] == 2
        finally:
            os.unlink(path)

    def test_csv_roundtrip(self, sample_data):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            path = f.name
        try:
            save_metadata(sample_data, path, "csv")
            loaded = load_metadata(path)
            assert len(loaded) == 2
            assert loaded[0]["prompt"] == "cat"
        finally:
            os.unlink(path)

    def test_yaml_roundtrip(self, sample_data):
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            path = f.name
        try:
            save_metadata(sample_data, path, "yaml")
            loaded = load_metadata(path)
            assert len(loaded) == 2
            assert loaded[0]["prompt"] == "cat"
        finally:
            os.unlink(path)

    def test_save_single_dict(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            path = f.name
        try:
            save_metadata({"prompt": "test"}, path, "json")
            loaded = load_metadata(path)
            assert len(loaded) == 1
            assert loaded[0]["prompt"] == "test"
        finally:
            os.unlink(path)

    def test_unsupported_format_raises(self):
        with pytest.raises(ValueError):
            save_metadata({}, "test.xml", "xml")

    def test_load_unsupported_format_raises(self):
        with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as f:
            path = f.name
        try:
            with pytest.raises(ValueError):
                load_metadata(path)
        finally:
            os.unlink(path)

    def test_csv_with_nested_data(self):
        data = [
            {"prompt": "test", "loras": [{"name": "a.safetensors", "weight": 0.5}]},
        ]
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            path = f.name
        try:
            save_metadata(data, path, "csv")
            loaded = load_metadata(path)
            assert loaded[0]["loras"] == [{"name": "a.safetensors", "weight": 0.5}]
        finally:
            os.unlink(path)
