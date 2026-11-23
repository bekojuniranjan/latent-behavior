import numpy as np
import pandas as pd
from sklearn.model_selection import BaseCrossValidator

class CategoryTimeSeriesSplit(BaseCrossValidator):
    def __init__(self, n_splits: int, category_col: str, time_col: str, test_size: int, gap: int=0):
        super().__init__()
        self.n_splits = n_splits
        self.category_col = category_col
        self.time_col = time_col
        self.test_size = test_size 
        self.gap = gap

    def split(self, X, y = None, groups = None):
        categories = X[self.category_col].to_numpy()
        timestamps = X[self.time_col].to_numpy() 

        category_positions = {}
        for category in pd.unique(categories):
            positions = np.flatnonzero(categories == category) 

            # sorting the positions by order
            order = np.argsort(timestamps[positions], kind='stable')
            positions = positions[order]

            n = len(positions)

            if n - self.n_splits * self.test_size - self.gap < 1:
                raise ValueError(f"Category {category} has insufficient samples for {self.n_splits} splits")
            category_positions[category] = positions

        for fold in range(self.n_splits):
            train_indices = []
            test_indices = []

            for category, positions in category_positions.items(): 
                n = len(positions)
                test_start = n - (self.n_splits - fold) * self.test_size
                test_end = test_start + self.test_size

                train_end = test_start - self.gap 

                train_indices.extend(positions[:train_end])
                test_indices.extend(positions[test_start: test_end])

            yield np.asarray(train_indices), np.asarray(test_indices)
        

    def get_n_splits(self, X=None, y=None, groups=None):
        return self.n_splits