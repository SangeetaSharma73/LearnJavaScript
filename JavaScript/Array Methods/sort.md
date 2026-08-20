# Sort Method

- The sort() method in JavaScript is used to sort the elements of an array.

It can sort:
strings
numbers
objects (based on a property)

1️⃣ Syntax
array.sort(compareFunction)

compareFunction (optional) determines the sorting order.

Parameters inside compare function:

(a, b)

a → first element

b → second element

Return value rules:

Return value Result
negative a comes before b
positive b comes before a
0 no change
2️⃣ Default Sorting (Strings)

If you don’t give a compare function, JavaScript sorts alphabetically.

const fruits = ["banana", "apple", "mango"];

fruits.sort();

console.log(fruits);
Output
["apple", "banana", "mango"]
3️⃣ Sorting Numbers (Important)

⚠️ By default JavaScript sorts numbers as strings, which causes problems.

Example:

const numbers = [10, 5, 100, 2];

numbers.sort();

console.log(numbers);
Output (Wrong)
[10, 100, 2, 5]

Because it compares characters, not numeric value.

4️⃣ Correct Numeric Sorting
Ascending Order
const numbers = [10, 5, 100, 2];

numbers.sort((a, b) => a - b);

console.log(numbers);
Output
[2, 5, 10, 100]
Descending Order
numbers.sort((a, b) => b - a);

Output

[100, 10, 5, 2]
5️⃣ Sorting Objects

Example using your students array.

const students = [
{ id: 1, name: "Aman", age: 22 },
{ id: 2, name: "Riya", age: 20 },
{ id: 3, name: "Rahul", age: 23 }
];
Sort by age
students.sort((a, b) => a.age - b.age);

console.log(students);
Output
[
{ id:2, name:"Riya", age:20 },
{ id:1, name:"Aman", age:22 },
{ id:3, name:"Rahul", age:23 }
]
6️⃣ What sort() Returns

sort() returns the sorted array.

⚠️ Important difference from map() and filter():

Method Returns Changes Original Array
map() new array ❌ No
filter() new array ❌ No
sort() sorted array ✅ Yes

Example:

const arr = [3,1,2];

arr.sort();

console.log(arr);

Output

[1,2,3]

Original array is modified.

7️⃣ Modern Safe Way (Without Mutating)
const sorted = [...arr].sort((a,b) => a-b);

This keeps original array safe.

8️⃣ Real Example (React/JS Apps)

Sort users by name:

users.sort((a, b) => a.name.localeCompare(b.name));

✅ Simple definition

sort() arranges elements of an array in a specific order and returns the sorted array, while modifying the original array.
