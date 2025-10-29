print(0.1 + 0.2 == 0.3)
x = 5       # int
x = "hello" # str
a, b, c = 1, 2, 3
a, b = b, a
name = "Alice"
print(f"Hello, {name}")  # f-string (recommended)
squares = [x for x in range(1,10)]
print(squares)
t = (1, 2, 3)
a, b, c = t
squares2 = {x: x*x for x in range(5)}
print(squares2)

def add(a, b=0, *args, **kwargs):
    return a + b + sum(args) + sum(kwargs.values())

print(add(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, x=11, y=12, z=13))
x = [[0]*3]*3
x[0][0] = 1
print(x)

class Person:
    def __init__(self, name):
        self.name = name
    
    def greet(self):
        return f"Hello, I’m {self.name}"

p = Person("Alice")
print(p.greet())

class Student(Person):
    def __init__(self, name, grade):
        super().__init__(name)
        self.grade = grade

s = Student("Bob", 90)
print(s.greet())

def extendList(val, list=[]):
    list.append(val)
    return list

list1 = extendList(10)
list2 = extendList(123, [])
list3 = extendList('a')

print(list1, list2, list3)

def example(*args, **kwargs):
    print(args)
    print(kwargs)

example(1, 2, 3, name="Alice", age=25)

print("---"*50)

class Person:
    def __repr__(self):
        return "Person(name='John')"
    def __str__(self):
        return "John"

p = Person()
print(str(p))   # John
print(repr(p))  # Person(name='John')

for i, val in enumerate(['a', 'b', 'c'], start=1):
    print(i, val)

names = ["Alice", "Bob"]
scores = [85, 90]
for name, score in zip(names, scores):
    print(name, score)
print(any([0, 1, 0]))  # True
print(all([1, 2, 3]))  # True
print(all([0, 2, 3]))  # True

print("==="*10)

nums = [1, 2, 3]
print(list(map(lambda x: x*2, nums)))  # [2, 4, 6]
print(list(filter(lambda x: x%2 == 0, nums)))  # [2]

from functools import reduce
print(reduce(lambda a, b: a+b, nums))  # 6


def append_item(item, items=[]):
    items.append(item)
    return items

list1 = append_item(1)
list2 = append_item(2)
list3 = append_item(3, [])

print(list1)
print(list2)
print(list3)

a = 256
b = 256
print(a is b)

x = 257
y = 257
print(x is y)

funcs = [lambda: i for i in range(3)]
results = [f() for f in funcs]
print(results)

from enum import Enum

class Color(Enum):
    RED = 1
    GREEN = 2
    BLUE = 3

print(Color.RED)
print(Color.RED.name, Color.RED.value)

x = 5
print(1 < x < 10)  # True