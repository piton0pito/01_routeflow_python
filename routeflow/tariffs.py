class TariffBook:
    def __init__(self):
        self.rates = {"north": 100, "south": 80}
        self.factors = {"standard": 1, "express": 2}
        self._listeners = []

    def subscribe(self, callback):
        self._listeners.append(callback)

    def update(self, zone, rate):
        if rate <= 0:
            raise ValueError("rate must be positive")
        self.rates[zone] = rate
        for callback in self._listeners:
            callback()

    def calculate(self, zone, weight, service):
        return self.rates[zone] * weight * self.factors[service]
