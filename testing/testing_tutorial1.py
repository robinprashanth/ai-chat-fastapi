print("Hello, World!")
print("*"*10)
x = 1
course = "python course"
print(course)
print(type(course))
print(course.upper())
print(course.find("c"))
print(course.replace("python", "Java"))
print("course" in course)
print(course.count("o"))
print(course.split(" "))
print(course.capitalize())
print(course.title())
print(course.strip())
friut = "Apple"

print(friut[0:5:2])
print(friut[::2])
print(friut[::-1])
print(friut[::-2])

for number in range(1,10,2):
    print(number)

def greet(name):
    print(f"Hello, {name}")

greet("John")