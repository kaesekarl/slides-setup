from .objects.slideCounter import Counter

# Shared presentation state. Imported by both the package root and the
# Slide subclass, so the counter is the same object everywhere.
count = Counter(1, 10)

SEPARATOR_COORDS = [(0, 3, 0), (0, -3, 0)]
SEPARATOR_TOP = SEPARATOR_COORDS[0]
SEPARATOR_BOT = SEPARATOR_COORDS[1]
