import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("render_casefile", ROOT / "scripts" / "render_casefile.py")
RENDERER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(RENDERER)


def example() -> dict:
    return json.loads((ROOT / "examples" / "minimal-casefile.json").read_text(encoding="utf-8"))


class RendererContractTests(unittest.TestCase):
    def test_renders_evidence_states_and_unrun_check(self) -> None:
        output = RENDERER.render(example())
        self.assertIn("**Observed:**", output)
        self.assertIn("**Inferred:**", output)
        self.assertIn("**Unverified:**", output)
        self.assertIn("_Not executed_", output)

    def test_rejects_pass_without_execution_metadata(self) -> None:
        casefile = example()
        casefile["verification"] = [{
            "command": "pytest",
            "status": "passed",
            "exit_code": 0,
            "detail": "Claimed pass without evidence.",
        }]
        with self.assertRaisesRegex(ValueError, "commit_sha"):
            RENDERER.render(casefile)

    def test_rejects_inference_without_basis(self) -> None:
        casefile = example()
        casefile["evidence"][1].pop("basis")
        with self.assertRaisesRegex(ValueError, "basis"):
            RENDERER.render(casefile)


if __name__ == "__main__":
    unittest.main()
