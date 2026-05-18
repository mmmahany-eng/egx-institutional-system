from abc import ABC, abstractmethod
import pandas as pd

class BaseCollector(ABC):
    @abstractmethod
    def collect(self) -> pd.DataFrame:
        raise NotImplementedError
