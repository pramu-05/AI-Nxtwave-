import os
import pickle
import tempfile
import unittest

from src.ml.predictor import TextClassifier


class TestTextClassifier(unittest.TestCase):
    def test_malformed_pickled_payload_is_treated_as_untrained(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, "classifier.pkl")
            with open(model_path, "wb") as handle:
                pickle.dump(["not", "a", "valid", "model"], handle)

            classifier = TextClassifier(model_path=model_path)

            self.assertFalse(classifier.is_trained)
            self.assertEqual(classifier.predict("artificial intelligence machine learning"), "Unknown")

    def test_training_and_prediction_work(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, "classifier.pkl")
            classifier = TextClassifier(model_path=model_path)
            classifier.train(
                [
                    "Artificial intelligence and machine learning research",
                    "Cyber security best practices for modern networks",
                ],
                ["Artificial Intelligence", "Cyber Security"],
            )

            self.assertTrue(classifier.is_trained)
            self.assertEqual(classifier.predict("artificial intelligence"), "Artificial Intelligence")


if __name__ == "__main__":
    unittest.main()
