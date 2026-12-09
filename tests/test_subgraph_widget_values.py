"""Regression tests for widget mapping when editor titles decorate node names."""
import importlib
import sys
import types
import unittest


def convert_with_fake_nodes(workflow):
    previous_nodes = sys.modules.get("nodes")
    previous_converter = sys.modules.pop("workflow_converter", None)
    fake_nodes = types.ModuleType("nodes")

    class KSampler:
        @classmethod
        def INPUT_TYPES(cls):
            return {"required": {
                "seed": ("INT", {"default": 0}),
                "steps": ("INT", {"default": 20}),
                "cfg": ("FLOAT", {"default": 8.0}),
                "sampler_name": (["euler", "heun"],),
                "scheduler": (["normal", "simple"],),
                "denoise": ("FLOAT", {"default": 1.0}),
            }}

    class SaveMesh:
        OUTPUT_NODE = True

        @classmethod
        def INPUT_TYPES(cls):
            return {"required": {"samples": ("LATENT",)}}

    fake_nodes.NODE_CLASS_MAPPINGS = {"KSampler": KSampler, "SaveMesh": SaveMesh}
    fake_nodes.NODE_DISPLAY_NAME_MAPPINGS = {}
    sys.modules["nodes"] = fake_nodes
    try:
        converter = importlib.import_module("workflow_converter")
        return converter.WorkflowConverter.convert_to_api(workflow)
    finally:
        sys.modules.pop("workflow_converter", None)
        if previous_converter is not None:
            sys.modules["workflow_converter"] = previous_converter
        if previous_nodes is None:
            sys.modules.pop("nodes", None)
        else:
            sys.modules["nodes"] = previous_nodes


class SubgraphWidgetValuesTests(unittest.TestCase):
    def test_widget_values_use_registered_class_when_editor_title_has_resolution_suffix(self):
        workflow = {
            "nodes": [
                {
                    "id": 1,
                    "type": "KSampler",
                    "inputs": [{"name": "seed", "type": "INT", "widget": {"name": "seed"}, "link": None}],
                    "outputs": [{"name": "LATENT", "type": "LATENT", "links": [1]}],
                    "properties": {"Node name for S&R": "KSampler (1024)"},
                    "widgets_values": [42, "randomize", 12, 7.5, "euler", "normal", 1],
                },
                {
                    "id": 2,
                    "type": "SaveMesh",
                    "inputs": [{"name": "samples", "type": "LATENT", "link": 1}],
                    "outputs": [],
                    "properties": {"Node name for S&R": "SaveMesh"},
                    "widgets_values": [],
                },
            ],
            "links": [[1, 1, 0, 2, 0, "LATENT"]],
        }

        prompt = convert_with_fake_nodes(workflow)

        self.assertEqual(prompt["1"]["inputs"]["steps"], 12)
        self.assertEqual(prompt["1"]["inputs"]["cfg"], 7.5)
        self.assertEqual(prompt["1"]["inputs"]["sampler_name"], "euler")
        self.assertEqual(prompt["1"]["inputs"]["scheduler"], "normal")
        self.assertEqual(prompt["1"]["inputs"]["denoise"], 1)


if __name__ == "__main__":
    unittest.main()
