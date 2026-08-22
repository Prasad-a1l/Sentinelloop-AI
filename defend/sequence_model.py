"""PyTorch Sequence Model for temporal transaction anomaly detection.

Implements an LSTM/GRU sequence encoder over sliding entity event histories
to capture sequential temporal transitions, velocity surges, and atypical progression.
"""

from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset


class TransactionLSTM(nn.Module):
    """Bidirectional LSTM over sequential transaction window vectors."""

    def __init__(self, input_dim: int, hidden_dim: int = 32, num_layers: int = 1, dropout: float = 0.1):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=False,
            dropout=dropout if num_layers > 1 else 0.0
        )
        self.fc = nn.Sequential(
            nn.Linear(hidden_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid()
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, (hn, _) = self.lstm(x)
        # Take the last time step
        last_hidden = out[:, -1, :]
        return self.fc(last_hidden).squeeze(-1)


class SequenceFraudModel:
    """Wrapper for PyTorch LSTM sequence classification with sliding window construction."""

    def __init__(self, seq_len: int = 5, hidden_dim: int = 32, epochs: int = 5, lr: float = 0.005):
        self.seq_len = seq_len
        self.hidden_dim = hidden_dim
        self.epochs = epochs
        self.lr = lr
        self.model: Optional[TransactionLSTM] = None
        self.input_dim: int = 0
        self.is_fitted: bool = False

    def _build_sequences(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """Constructs sliding window sequences of shape (N, seq_len, input_dim)."""
        n_samples, n_features = X.shape
        padded_X = np.pad(X, ((self.seq_len - 1, 0), (0, 0)), mode="edge")

        sequences = []
        for i in range(n_samples):
            window = padded_X[i:i + self.seq_len]
            sequences.append(window)

        seq_array = np.array(sequences, dtype=np.float32)
        if y is not None:
            return seq_array, y.astype(np.float32)
        return seq_array, None

    def fit(self, X_train: np.ndarray, y_train: np.ndarray) -> "SequenceFraudModel":
        seq_X, seq_y = self._build_sequences(X_train, y_train)
        self.input_dim = seq_X.shape[2]

        self.model = TransactionLSTM(input_dim=self.input_dim, hidden_dim=self.hidden_dim)
        dataset = TensorDataset(torch.from_numpy(seq_X), torch.from_numpy(seq_y))
        loader = DataLoader(dataset, batch_size=256, shuffle=True)

        criterion = nn.BCELoss()
        optimizer = optim.Adam(self.model.parameters(), lr=self.lr)

        self.model.train()
        for epoch in range(self.epochs):
            for batch_x, batch_y in loader:
                optimizer.zero_grad()
                preds = self.model(batch_x)
                loss = criterion(preds, batch_y)
                loss.backward()
                optimizer.step()

        self.is_fitted = True
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted or self.model is None:
            # Fallback if sequence model not trained
            return np.zeros(len(X), dtype=float)

        seq_X, _ = self._build_sequences(X)
        self.model.eval()
        with torch.no_grad():
            tensor_x = torch.from_numpy(seq_X)
            preds = self.model(tensor_x).cpu().numpy()
        return preds.astype(float)
