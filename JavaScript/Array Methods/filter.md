# filter method

- The filter() method in JavaScript is used to create a new array containing only the elements that pass a specific condition.

It is very commonly used when you want to search, remove, or keep certain items in an array.

1️⃣ Syntax
array.filter(callback(element, index, array))

Parameters

element → current element being processed

index (optional) → index of the element

array (optional) → original array

The callback must return true or false.

true → element is kept in the new array

false → element is removed

2️⃣ Simple Example
const numbers = [1, 2, 3, 4, 5];

const evenNumbers = numbers.filter(num => num % 2 === 0);

console.log(evenNumbers);
Output
[2, 4]
How it works
Number Condition num % 2 === 0 Result
1 false removed
2 true kept
3 false removed
4 true kept
5 false removed
3️⃣ Example with Objects (Students)

Using your previous data:

const students = [
{ id: 1, name: "Aman", age: 22, subject: "Math" },
{ id: 2, name: "Riya", age: 20, subject: "Science" },
{ id: 3, name: "Rahul", age: 23, subject: "English" },
];
Filter students by subject
const scienceStudents = students.filter(
student => student.subject === "Science"
);

console.log(scienceStudents);
Output
[
{ id: 2, name: "Riya", age: 20, subject: "Science" }
]
4️⃣ What filter() Returns

filter() always returns a new array.

Possible results:

Case Result
Condition matches elements New array with those elements
No match Empty array []
Many matches Array with multiple elements

Example:

const result = students.filter(s => s.age > 21);
console.log(result);

Output:

[
{ id:1, name:"Aman", age:22, subject:"Math"},
{ id:3, name:"Rahul", age:23, subject:"English"}
]
5️⃣ Important Points

Works only on arrays

Returns a new array

Does not modify the original array

Keeps elements where condition is true

6️⃣ Quick Difference (Important for Interviews)
Method Purpose Returns
map() Transform data New array
filter() Select specific items New array
find() Find first matching item Single object

✅ Simple definition

filter() checks every element in an array and returns a new array containing only the elements that satisfy the condition.

If you want, I can also show you how map, filter, and find are used together in real React CRUD apps, which is a very common interview ques
