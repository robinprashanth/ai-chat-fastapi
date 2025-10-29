class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def bark(self):
        print(f"{self.name} is barking")

dog1 = Dog("Buddy", 3)
dog1.bark()

print("==="*10)

import sys

print(sys.argv)


# lambda function
lambda_function = lambda x: x*2
print(lambda_function(5))

result = map(lambda x: x*2, [1,2,3,4,5])
print(list(result))

filtered_result = filter(lambda x: x%2==0, [1,2,3,4,5])
print(list(filtered_result))