d={'apple':5,'banana':3}
total=sum(d.values())
for k,v in d.items():
    print(f'{k}: {v/total*100:.1f}%')