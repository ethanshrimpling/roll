class Environment:
    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent

    def define(self, name, value):
        """Create (or replace) name in this scope.  Used by let."""
        self.values[name] = value

    def lookup(self, name):
        """Return the value of the nearest name.  Raises KeyError if there is none."""
        scope = self
        while scope is not None:
            if name in scope.values:
                return scope.values[name]
            scope = scope.parent
        raise KeyError(name)

    def assign(self, name, value):
        """Update the nearest existing name.  Raises KeyError if there is none."""
        scope = self
        while scope is not None:
            if name in scope.values:
                scope.values[name] = value
                return
            scope = scope.parent
        raise KeyError(name)

    def child(self):
        """A new scope nested inside this one."""
        return Environment(self)
