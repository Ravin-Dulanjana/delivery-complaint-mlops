"""A good model must pass the release gate and a broken one must fail it."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dataset import build_model, split_complaints
from evaluate import score
from gate import passes


class ReleaseGate(unittest.TestCase):
    def setUp(self):
        self.split = split_complaints(ROOT / "data/complaints.csv")

    def evaluate(self, train_labels):
        train_texts, test_texts, _, test_labels = self.split
        model = build_model()
        model.fit(train_texts, train_labels)
        report = score(test_labels, model.predict(test_texts))
        print(report["multiclass_classification_metrics"])
        return passes(report)

    def test_real_model_passes(self):
        self.assertTrue(self.evaluate(self.split[2]))

    def test_model_trained_on_scrambled_labels_fails(self):
        labels = self.split[2]
        order = ["billing", "damaged_goods", "quality", "short_shipment"]
        scrambled = [order[index % 4] for index in range(len(labels))]
        self.assertFalse(self.evaluate(scrambled))


if __name__ == "__main__":
    unittest.main()
