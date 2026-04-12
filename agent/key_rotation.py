class RotatingKeyManager:
    def __init__(self, keys: list[str]):
        self.keys = [k for k in keys if k]
        self.index = 0

    def next_key(self) -> str:
        if not self.keys:
            raise ValueError('No hay API keys configuradas para este proveedor.')
        key = self.keys[self.index]
        self.index = (self.index + 1) % len(self.keys)
        return key

    def all_attempts(self):
        if not self.keys:
            raise ValueError('No hay API keys configuradas para este proveedor.')
        for _ in range(len(self.keys)):
            yield self.next_key()
