import React from "react";
import { useState, useEffect } from "react";
import axios from "axios";

function Todos() {
  const [todos, setTodos] = useState([]);

  const fetchTodos = async () => {
    try {
      const res = await axios.get("https://jsonplaceholder.typicode.com/todos");
      setTodos(res.data);
    } catch (err) {
      console.log(err);
    }
  };

  useEffect(() => {
    fetchTodos();
  }, [todos]);
  return (
    <div>
      <h1>Hello, World!</h1>
      <div>
        {todos.map((todo) => (
          <div key={todo.id}>
            <p>Title: {todo.title}</p>
            <p>Task: {todo.userId}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

export default Todos;
