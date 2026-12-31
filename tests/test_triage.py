"""Safety and failure handling, tested with stand-ins for AWS."""

import io
import json
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
os.environ.update(GUARDRAIL_ID="test", GUARDRAIL_VERSION="1")

from triage import mask, triage

GOOD = json.dumps({"summary": "Chicken missing.", "handover_note": "Check the load sheet.", "urgency": "high"})


class SageMaker:
    def __init__(self, fail=False, score=0.9):
        self.fail, self.score, self.sent = fail, score, None

    def invoke_endpoint(self, **request):
        if self.fail:
            raise TimeoutError()
        self.sent = request["Body"]
        body = {"category": "short_shipment", "score": self.score, "modelVersion": "v1"}
        return {"Body": io.BytesIO(json.dumps(body).encode())}


class Bedrock:
    def __init__(self, reply=GOOD, down=False, block=None):
        self.reply, self.down, self.block = reply, down, block

    def apply_guardrail(self, source, content, **_):
        if source == self.block:
            return {"action": "GUARDRAIL_INTERVENED",
                    "assessments": [{"contentPolicy": {"filters": [{"action": "BLOCKED"}]}}]}
        return {"action": "NONE"}

    def converse(self, **_):
        if self.down:
            raise ConnectionError()
        return {"output": {"message": {"content": [{"text": self.reply}]}}}


class Triage(unittest.TestCase):
    def test_masks_email_and_phone(self):
        self.assertEqual(mask("a@example.com 077 123 4567"), "[EMAIL] [PHONE]")

    def test_personal_data_never_reaches_the_model(self):
        sagemaker = SageMaker()
        triage("Short delivery, mail a@example.com", sagemaker, Bedrock())
        self.assertNotIn("example.com", sagemaker.sent)

    def test_normal_complaint_is_routed(self):
        self.assertEqual(triage("missing chicken", SageMaker(), Bedrock())["status"], "routed")

    def check_review(self, reason, sagemaker=None, bedrock=None):
        result = triage("missing chicken", sagemaker or SageMaker(), bedrock or Bedrock())
        self.assertEqual((result["status"], result["reason"]), ("manual_review", reason))
        self.assertNotIn("summary", result)

    def test_failures_and_unsafe_content_go_to_review(self):
        self.check_review("input blocked by guardrail", bedrock=Bedrock(block="INPUT"))
        self.check_review("output blocked by guardrail", bedrock=Bedrock(block="OUTPUT"))
        self.check_review("summary unavailable", bedrock=Bedrock(down=True))
        self.check_review("classifier unavailable", sagemaker=SageMaker(fail=True))
        self.check_review("low confidence", sagemaker=SageMaker(score=0.1))
        self.check_review("foundation model output failed validation", bedrock=Bedrock(reply="not json"))
        leak = GOOD.replace("Check the load sheet.", "Email a@example.com")
        self.check_review("foundation model output failed validation", bedrock=Bedrock(reply=leak))


if __name__ == "__main__":
    unittest.main()
