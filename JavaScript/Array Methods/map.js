const students = [
  { id: 1, name: "Aman", age: 22, subject: "Math" },
  { id: 2, name: "Riya", age: 20, subject: "Science" },
  { id: 3, name: "Rahul", age: 23, subject: "English" },
];

// Exercises

// 1️⃣ Show all student names using map
// 2️⃣ Search student by name using filter
// 3️⃣ Filter students by subject
// 4️⃣ Sort students by age
// If you master these, React CRUD becomes easy.

const names = students.map((student) => student.name);
console.log(names);

const filterStudent = students.filter((student) => student.name === "Riya");
console.log(filterStudent);

const filterBySub = students.filter((student) => student.subject === "English");
console.log(filterBySub);

const sortByAge = students.sort((a, b) => a.age - b.age);
console.log(sortByAge);
