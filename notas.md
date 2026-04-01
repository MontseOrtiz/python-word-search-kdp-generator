def -> funciones
def significa definir una función.

Ejemplo simple:

def saludar():
    print("Hola")

Uso:

saludar()



Las class en Python son igual que las clases en Js; solamente que el constructor se define como si fuera una funcion de Python 
class en Python (equivalente a clases en JS)

En Python, class sirve para crear un tipo de objeto que agrupa datos y funciones.

En JavaScript sería algo así:

class WordSearchGenerator {
  constructor(words) {
    this.words = words
  }

  generatePuzzle() {
    console.log("generating...")
  }
}

En Python se ve así:

class WordSearchGenerator:

    def __init__(self, words):
        self.words = words

    def generate_puzzle(self):
        print("generating...")

💡 Diferencias importantes:

En Python la indentación define el bloque

No hay {}

Métodos dentro de una clase

Cuando una función está dentro de una clase se llama método.

Ejemplo:

class Persona:

    def saludar(self):
        print("Hola")


Qué es self

Esto es MUY importante.

self es la referencia al objeto actual.
Por qué usamos self

Después podemos usar esos valores en cualquier función de la clase.

En JavaScript sería equivalente a:

this

Ejemplo en JS:

class Persona {
  constructor(nombre) {
    this.nombre = nombre
  }
}

En Python:

class Persona:

    def __init__(self, nombre):
        self.nombre = nombre

Aquí:

self.nombre

significa:

propiedad del objeto


Qué es __init__

Esta es la parte que más confunde.

__init__ es el constructor de la clase.

Se ejecuta automáticamente cuando creas un objeto.

Ejemplo:

class Persona:

    def __init__(self, nombre):
        self.nombre = nombre

Uso:

p = Persona("Montse")

Cuando haces esto:

Persona("Montse")

Python ejecuta automáticamente:

__init__(self, "Montse")


