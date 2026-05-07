import time


class SimpleCache:
    """
    Caché en memoria muy sencilla.
    Guarda los datos durante 'ttl_seconds' segundos.
    Cuando pasa ese tiempo, los datos se borran y se vuelven a pedir a la API.
    """

    def __init__(self, ttl_seconds=600):
        self._store = {}        # diccionario: clave -> (dato, timestamp)
        self.ttl = ttl_seconds  # tiempo de vida en segundos (600 = 10 min)

    def get(self, key):
        if key in self._store:
            data, saved_at = self._store[key]
            if time.time() - saved_at < self.ttl:
                return data             # dato todavía válido
            del self._store[key]        # caducado, lo eliminamos
        return None

    def set(self, key, data):
        self._store[key] = (data, time.time())

    def size(self):
        return len(self._store)
