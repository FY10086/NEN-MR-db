import unittest
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
from urllib.error import HTTPError

from fastapi import HTTPException

from visualization_app.backend.api import (
    AIChatMessage,
    _compact_context_for_retry,
    _call_chat_completion,
    _consume_ai_chat_quota,
    _refund_ai_chat_quota,
    _validate_follow_up_messages,
    LLM_RETRYABLE_HTTP_STATUS_CODES,
    LLM_TIMEOUT_SECONDS,
)


def _large_report() -> str:
    rows = "\n".join(
        f"GENE{i}\tInverse variance weighted\t{1 + i / 100:.2f}\t0.00{i}\t100000\t"
        + "Long source-specific interpretation note retained only in the full-column retry."
        for i in range(120)
    )
    return f"""<!-- downstream-only instructions that should be removed -->
---
module: test
---
# Direct task for the LLM

## 1. Metadata
| Field | Value |
|---|---|
| NEN endpoint | Lung NEN |
| Endpoint interpretation rule | All endpoints are NEN-related outcomes. |

## 2. Query conditions
| Query condition | Current value |
|---|---|
| Gene | TEST1 |
| FDR threshold | 0.05 |

## 3. Complete result report
Strongest result: OR 1.42, P 0.001, FDR 0.01.
Sensitivity: heterogeneity P 0.4, pleiotropy P 0.5.

## 4. Full result tables
```tsv
gene\tmethod\tor\tfdr\tsample_exposure\tclinical_feature_interpretation_note
{rows}
```

## 5. Result interpretation
The result is exploratory genetic evidence, not clinical proof.

## 6. Figure-underlying data tables
```tsv
gene\tmethod\tor\tfdr\tsample_exposure\tclinical_feature_interpretation_note
{rows}
```

## 7. Biological meaning and caution
Expression localization is contextual evidence and not causal proof.

## 8. AI web-search prompt
Search the web and write a long report.

## 9. Expected downstream report format
Many downstream-only formatting instructions.
"""


class AIChatRetryTests(unittest.TestCase):
    def test_follow_up_requires_a_completed_interpretation(self):
        _validate_follow_up_messages([])
        with self.assertRaises(HTTPException):
            _validate_follow_up_messages([AIChatMessage(role="user", content="What does this OR mean?")])
        _validate_follow_up_messages([
            AIChatMessage(role="user", content="Interpret the analysis results."),
            AIChatMessage(role="assistant", content="The strongest record is exploratory."),
            AIChatMessage(role="user", content="What does this OR mean?"),
        ])

    def test_default_provider_timeout_is_unlimited(self):
        self.assertIsNone(LLM_TIMEOUT_SECONDS)

    def test_cloudflare_524_is_retryable(self):
        self.assertIn(524, LLM_RETRYABLE_HTTP_STATUS_CODES)

    def test_non_transient_provider_errors_are_not_retryable(self):
        self.assertNotIn(401, LLM_RETRYABLE_HTTP_STATUS_CODES)
        self.assertNotIn(413, LLM_RETRYABLE_HTTP_STATUS_CODES)

    def test_retry_context_compaction_preserves_core_evidence(self):
        full = _large_report()
        compact = _compact_context_for_retry(full, 1)
        final = _compact_context_for_retry(full, 2)

        self.assertLess(len(compact), len(full))
        self.assertLess(len(final), len(compact))
        for context in (compact, final):
            self.assertIn("Lung NEN", context)
            self.assertIn("OR 1.42", context)
            self.assertIn("heterogeneity P 0.4", context)
            self.assertIn("not causal proof", context)
            self.assertNotIn("AI web-search prompt", context)
            self.assertNotIn("Figure-underlying data tables", context)
            self.assertEqual(context.count("```") % 2, 0)
        self.assertIn("GENE9", compact)
        self.assertIn("GENE9", final)

    def test_524_retry_uses_smaller_context(self):
        requests = []

        class SuccessfulResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return b'{"choices":[{"message":{"content":"Recovered"}}]}'

        def fake_urlopen(request, timeout):
            requests.append((request.data, timeout))
            if len(requests) == 1:
                raise HTTPError(
                    request.full_url,
                    524,
                    "A timeout occurred",
                    {},
                    None,
                )
            return SuccessfulResponse()

        with (
            mock.patch("visualization_app.backend.api._chat_settings", return_value=("https://provider.example/v1", "key", "model", "high", None, 0)),
            mock.patch("visualization_app.backend.api.urlopen", side_effect=fake_urlopen),
            mock.patch("visualization_app.backend.api.LLM_PROXY_URL", ""),
            mock.patch("visualization_app.backend.api.LLM_MAX_RETRIES", 3),
            mock.patch("visualization_app.backend.api.time.sleep"),
        ):
            result = _call_chat_completion(_large_report(), [])

        self.assertEqual(result["message"], "Recovered")
        self.assertEqual(len(requests), 2)
        self.assertIsNone(requests[0][1])
        self.assertNotIn("max_tokens", json.loads(requests[0][0]))
        self.assertLess(len(requests[1][0]), len(requests[0][0]))

    def test_date_scoped_ip_exemption_does_not_touch_quota(self):
        request = SimpleNamespace(
            headers={"x-forwarded-for": "203.0.113.42, 192.0.2.1"},
            client=SimpleNamespace(host="192.0.2.1"),
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            quota_path = root / "quota.json"
            exemption_path = root / "exemptions.json"
            quota_path.write_text('{"2026-07-27|203.0.113.42": 2}', encoding="utf-8")
            exemption_path.write_text(
                json.dumps({"2026-07-27": ["203.0.113.42"]}),
                encoding="utf-8",
            )
            with (
                mock.patch("visualization_app.backend.api.LLM_QUOTA_PATH", quota_path),
                mock.patch("visualization_app.backend.api.LLM_QUOTA_LOCK_PATH", root / "quota.lock"),
                mock.patch("visualization_app.backend.api.LLM_QUOTA_EXEMPTIONS_PATH", exemption_path),
                mock.patch("visualization_app.backend.api.datetime") as datetime_mock,
            ):
                datetime_mock.now.return_value.date.return_value.isoformat.return_value = "2026-07-27"
                remaining = _consume_ai_chat_quota(request)
                _refund_ai_chat_quota(request)

            self.assertEqual(remaining, -1)
            self.assertEqual(
                json.loads(quota_path.read_text(encoding="utf-8")),
                {"2026-07-27|203.0.113.42": 2},
            )


if __name__ == "__main__":
    unittest.main()
