# Map Method

- In JavaScript, the map() method is used to create a new array by applying a function to every element of an existing array.

It is part of the Array prototype, so you can use it with any array.

1. Basic Syntax
   array.map(callbackFunction(element, index, array))

Parameters:

element → current item being processed

index (optional) → index of the current item

array (optional) → the original array

2. How map() Works

JavaScript takes the original array.

It runs the callback function on each element.

Whatever the callback returns becomes the element in the new array.

It does not modify the original array.

3. Example: Doubling Numbers
   const numbers = [1, 2, 3, 4];

const doubled = numbers.map(num => num \* 2);

console.log(doubled);

Output

[2, 4, 6, 8]

Explanation

1 → 1×2 → 2

2 → 2×2 → 4

3 → 3×2 → 6

4 → 4×2 → 8

4. What map() Returns

map() always returns a new array.

Example:

const arr = [1, 2, 3];

const result = arr.map(x => x + 1);

console.log(result);

Output:

[2, 3, 4]

Original array remains:

[1, 2, 3]

5. Example with Objects
   const users = [
   { name: "Aman", age: 20 },
   { name: "Ravi", age: 25 }
   ];

const names = users.map(user => user.name);

console.log(names);

Output:

["Aman", "Ravi"]
