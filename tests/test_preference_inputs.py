"""Exercise malformed input through both the validator and its command line."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.validate_preference_wedge import (
    MAX_BYTES, ContractError, load_document, main, validate_document, validate_schema,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/preference-evidence-wedge.v1.schema.json"
EXAMPLE = ROOT / "examples/preference-evidence-wedge/project-only.json"


class PreferenceInputs(unittest.TestCase):
    def assert_cli_error(self, schema, document, message):
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors), self.assertRaises(SystemExit) as caught:
            main(["--schema", str(schema), str(document)])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn(message, errors.getvalue())
        self.assertNotIn("Traceback", errors.getvalue())

    def test_bad_candidate_and_decision_types(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            for key, field in (("candidate", "value"), ("decision", "outcome")):
                for bad in ([], {}, True, None):
                    with self.subTest(key=key, field=field, bad=bad):
                        document = load_document(EXAMPLE)
                        document[key][field] = bad
                        with self.assertRaises(ContractError) as error:
                            validate_document(document)
                        self.assertIn(f"{key}.{field}:", str(error.exception))
                        path.write_text(json.dumps(document), encoding="utf-8")
                        self.assert_cli_error(SCHEMA, path, f"{key}.{field}:")

    def test_bound_is_enforced_during_read(self):
        class LimitedStream(io.BytesIO):
            def read(self, size=-1):
                if size != MAX_BYTES + 1 or self.tell():
                    raise AssertionError("expected one bounded read")
                return super().read(size)

        stream = LimitedStream(b" " * (MAX_BYTES + 8))
        with patch.object(Path, "open", return_value=stream) as opened:
            with self.assertRaisesRegex(ContractError, "file exceeds"):
                load_document("input.json")
        opened.assert_called_once_with("rb")
        self.assertTrue(stream.closed)

    def test_schema_and_document_accept_exact_limit_then_reject_one_more(self):
        with tempfile.TemporaryDirectory() as folder:
            for source in (SCHEMA, EXAMPLE):
                with self.subTest(source=source):
                    path = Path(folder) / source.name
                    padded = source.read_bytes().ljust(MAX_BYTES, b" ")
                    path.write_bytes(padded)
                    self.assertEqual(load_document(path), load_document(source))
                    path.write_bytes(padded + b" ")
                    args = (path, EXAMPLE) if source == SCHEMA else (SCHEMA, path)
                    self.assert_cli_error(*args, f"file exceeds {MAX_BYTES} bytes")

    def test_pinned_schema_ignores_object_order_but_rejects_weakened_rules(self):
        schema = load_document(SCHEMA)
        validate_schema(dict(reversed(list(schema.items()))))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "schema.json"
            for section in ("$defs", "oneOf", "additionalProperties"):
                with self.subTest(section=section):
                    mutated = load_document(SCHEMA)
                    if section == "$defs":
                        mutated[section]["actor"] = {}
                    elif section == "oneOf":
                        mutated[section] = [{}]
                    else:
                        mutated[section] = True
                    with self.assertRaisesRegex(ContractError, "schema digest"):
                        validate_schema(mutated)
                    path.write_text(json.dumps(mutated), encoding="utf-8")
                    self.assert_cli_error(path, EXAMPLE, "schema digest")

    def test_recursion_error_from_decoder_is_a_contract_error(self):
        with patch("scripts.validate_preference_wedge.json.loads", side_effect=RecursionError):
            with self.assertRaisesRegex(ContractError, "nesting"):
                load_document(EXAMPLE)

    def test_deep_array_is_rejected_even_if_the_decoder_can_parse_it(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "nested.json"
            path.write_bytes(b"[" * 32000 + b"]" * 32000)
            # A nonrecursive decoder can reach the root-object check instead.
            self.assert_cli_error(SCHEMA, path, "error:")
