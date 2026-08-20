import "./Navbar.css";

function Navbar() {
  return (
    <nav className="navbar">
      <div className="logo">Student Manager</div>

      <ul className="nav-links">
        <li>Home</li>
        <li>Students</li>
        <li>About</li>
        <li>Contact</li>
      </ul>
    </nav>
  );
}

export default Navbar;
