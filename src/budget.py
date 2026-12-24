from dataclasses import dataclass

@dataclass
class Budget:
    cap: float
    spent_estimate: float = 0.0

    def reserve(self, amount: float, label: str) -> None:
        if amount < 0:
            raise ValueError("Cost estimate cannot be negative")
        projected = self.spent_estimate + amount
        if projected > self.cap:
            raise RuntimeError(
                f"Budget guard stopped before {label}: estimated ₹{projected:.2f} "
                f"would exceed ₹{self.cap:.2f}."
            )
        self.spent_estimate = projected

    def report(self) -> str:
        return f"Estimated spend: ₹{self.spent_estimate:.2f} / ₹{self.cap:.2f}"
