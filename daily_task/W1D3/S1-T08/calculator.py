print("---calculator---")

n1=float(input("enter the first number: "))
n2=float(input("enter the second number: "))

print("\nSelect an operation:")
print("1.+ 2.- 3.* 4./")

choice=input("Enter your choice(1-4):")

if choice=="1":
    result=n1+n2
    print (f"result:{result}")

elif choice=="2":
    result=n1-n2
    print (f"result:{result}")

elif choice=="3":
    result=n1*n2
    print (f"result:{result}")

elif choice=="4":
    if n2==0:
        print("ERROR: Division by zero is not allowed")
    result=n1/n2
    print (f"result:{result}")

else:
    print("Invalid choice. Please choose between 1 and 4")



