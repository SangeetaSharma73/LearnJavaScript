import { useState, useEffect } from "react";
import "./Student.css";
const studentsData = [
  {
    id: 1,
    name: "Siya",
    age: 23,
    subject: "Math",
  },
  {
    id: 2,
    name: "Diya",
    age: 29,
    subject: "English",
  },
  {
    id: 3,
    name: "Kiya",
    age: 13,
    subject: "Hindi",
  },
  {
    id: 4,
    name: "Riya",
    age: 20,
    subject: "Science",
  },
  {
    id: 5,
    name: "Arjun",
    age: 22,
    subject: "Physics",
  },
];

function Student() {
  const [students, setStudents] = useState(() => {
    const savedStudents = localStorage.getItem("students");
    if (savedStudents) {
      return JSON.parse(savedStudents);
    } else {
      return studentsData;
    }
  });
  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [subject, setSubject] = useState("");
  const [editId, setEditId] = useState(null);
  const [search, setSearch] = useState("");
  let processedStudents = [...students];
  const [subjectFilter, setSubjectFilter] = useState("all");
  const [sortOrder, setSortOrder] = useState("");

  if (search) {
    processedStudents = processedStudents.filter((student) =>
      student.name.toLowerCase().includes(search.toLowerCase()),
    );
  }

  if (subjectFilter !== "all") {
    processedStudents = processedStudents.filter(
      (student) => student.subject.toLowerCase() === subjectFilter,
    );
  }

  if (sortOrder === "asc") {
    processedStudents = processedStudents.sort((a, b) => a.age - b.age);
  }

  if (sortOrder === "desc") {
    processedStudents = processedStudents.sort((a, b) => b.age - a.age);
  }
  const handleAdd = () => {
    const newStudent = {
      id: Date.now(),
      name: name,
      age: age,
      subject: subject,
    };
    if (name === "") {
      return;
    }
    if (age === "") {
      return;
    }
    if (subject === "") {
      return;
    }
    const allStudents = [...students, newStudent];
    console.log(allStudents);
    setStudents(allStudents);

    setName("");
    setAge("");
    setSubject("");
  };

  const handleEdit = (student) => {
    setEditId(student.id);
    setName(student.name);
    setAge(student.age);
    setSubject(student.subject);
  };

  const handleEditData = () => {
    const updatedStudent = students.map((student) =>
      student.id === editId
        ? { ...student, name: name, age: age, subject: subject }
        : student,
    );
    setStudents(updatedStudent);
    setName("");
    setAge("");
    setSubject("");
  };

  const handleDelete = (id) => {
    const newStudents = students.filter((student) => student.id !== id);
    setStudents(newStudents);
  };

  useEffect(() => {
    localStorage.setItem("students", JSON.stringify(students));
  }, [students]);
  return (
    <>
      <input
        type="text"
        value={name}
        placeholder="enter name"
        onChange={(e) => setName(e.target.value)}
      />
      <input
        type="number"
        value={age}
        placeholder="enter age"
        onChange={(e) => setAge(e.target.value)}
      />
      <input
        type="text"
        value={subject}
        placeholder="enter subject"
        onChange={(e) => setSubject(e.target.value)}
      />

      <input
        type="text"
        placeholder="search"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
      />
      <select
        value={subjectFilter}
        onChange={(e) => setSubjectFilter(e.target.value)}
      >
        <option value="all">All</option>
        <option value="hindi">Hindi</option>
        <option value="english">English</option>
        <option value="math">Math</option>
      </select>

      <button onClick={() => setSortOrder("asc")}>Sort Age By Asc</button>
      <button onClick={() => setSortOrder("desc")}>Sort Age By Desc</button>
      {editId !== null ? (
        <button onClick={handleEditData}>Update Student</button>
      ) : (
        <button onClick={handleAdd}>Add Student</button>
      )}

      <div className="student-container">
        {processedStudents.map((student) => (
          <div key={student.id} className="student-card">
            <p>Name: {student.name}</p>
            <p>Age: {student.age}</p>
            <p>Subject: {student.subject}</p>
            <button onClick={() => handleEdit(student)}>Edit</button>

            <button onClick={() => handleDelete(student.id)}>Delete</button>
          </div>
        ))}
      </div>
    </>
  );
}

export default Student;
