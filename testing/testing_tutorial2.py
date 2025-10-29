name = "John"
print("jo" in name)
print(name[:2])

print(abs(-5.5))

from enum import Enum
class Color(Enum):
    RED = 1
    GREEN = 2
    BLUE = 3

print(Color.RED)
print(Color.RED.value)
print(Color.RED.name)

# age= input()
# print(age)

set1 = {"22", 2, "hello"}
print(set1.pop())

items = [1,2,3,4,5]
print(id(items))
age = 11
print(id(age))

age = age + 23
print(id(age))

for index, item in enumerate(items):
    print(index, item)