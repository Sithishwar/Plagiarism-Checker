try:
    data=open('file.txt').read()
    print(data.upper())
except:
    print('error')