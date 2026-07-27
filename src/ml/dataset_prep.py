import os
from typing import List, Tuple


def sample_training_data() -> Tuple[List[str], List[str]]:
    texts = [
        "Artificial intelligence enables machines to learn patterns from data and solve complex problems.",
        "Cyber security protects networks and systems from malicious attacks and data breaches.",
        "Cloud computing provides scalable on-demand computing resources over the internet.",
        "Robotics combines sensors, actuators, and control systems to automate physical tasks.",
        "Machine learning research develops algorithms that improve with experience and feedback.",
        "Encryption and authentication are core methods used in cyber security systems.",
        "Distributed cloud platforms simplify deployment and resilience for enterprise workloads.",
        "Industrial robots improve manufacturing throughput and precision in automation.",
    ]
    labels = [
        "Artificial Intelligence",
        "Cyber Security",
        "Cloud Computing",
        "Robotics",
        "Artificial Intelligence",
        "Cyber Security",
        "Cloud Computing",
        "Robotics",
    ]
    return texts, labels
