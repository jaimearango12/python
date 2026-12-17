

numeros = (4, 7, 10, 3, 8)
contador = 0
for n in numeros:
   if n % 2 == 0:
       contador += 1
print(contador)

def descomponer(numero):
    resultado = []
    divisor=2
    while numero > 1:
     if numero % divisor == 0:
         resultado.append(divisor)    
         numero = numero // divisor 
     else:
        divisor += 1
    return resultado

print(descomponer(12))