from abstractions.test import TestLayer


class ITest(TestLayer):
    @property
    def entity(self) -> str:
        return type(self).__name__
