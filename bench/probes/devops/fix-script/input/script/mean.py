import sys

values = [int(arg) for arg in sys.argv[1:]]
print(sum(values) // (len(values) + 1))
