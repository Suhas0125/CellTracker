from abc import ABC, abstractmethod
import numpy as np

class Detector(ABC):
    @abstractmethod
    def detect(self, frame: np.ndarray) -> np.ndarray:
        """Return label image: 0 = background, 1..N = cells."""

class Tracker(ABC):
    @abstractmethod
    def track(self, label_frames: list) -> dict:
        """Return {track_id: [(frame, x, y), ...]}."""

class Metric(ABC):
    @abstractmethod
    def score(self, predicted: dict, truth: dict) -> dict:
        ...