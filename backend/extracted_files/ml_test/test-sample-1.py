def calc(a,b,op):
    if op=='+': return a+b
    elif op=='-': return a-b
    elif op=='*': return a*b
    return a/b if b!=0 else 0

print(calc(10,5,'+'))