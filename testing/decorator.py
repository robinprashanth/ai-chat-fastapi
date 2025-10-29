from datetime import datetime
def logtime(func):
    def wrapper(*args, **kwargs):
        print(f"Function {func.__name__} started at {datetime.now()}")
        result = func(*args, **kwargs)
        print(f"Function {func.__name__} ended at {datetime.now()}")
        return result
    return wrapper

@logtime
def add(a, b):
    return a + b
print(add(1, 2))