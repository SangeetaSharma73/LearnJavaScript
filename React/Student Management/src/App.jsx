import { useState } from "react";
import "./App.css";
import Student from "./components/student";
import Navbar from "./components/Navbar";
import Todos from "./components/Todos";

function App() {
  return (
    <>
      <Navbar />
      <Student />
      <Todos />
    </>
  );
}

export default App;
