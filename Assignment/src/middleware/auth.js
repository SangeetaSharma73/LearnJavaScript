const jwt = require("jsonwebtoken");
const Employee = require("../models/Employee");

async function protect(req, res, next) {
  try {
    const authHeader = req.headers.authorization || "";
    const [scheme, token] = authHeader.split(" ");

    if (scheme !== "Bearer" || !token) {
      return res.status(401).json({ success: false, message: "Authentication required. Provide a Bearer token." });
    }

    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    const employee = await Employee.findById(decoded.employeeId).select("_id name email");

    if (!employee) {
      return res.status(401).json({ success: false, message: "Account no longer exists. Please log in again." });
    }

    req.employee = employee;
    next();
  } catch (error) {
    if (error.name === "TokenExpiredError" || error.name === "JsonWebTokenError") {
      return res.status(401).json({ success: false, message: "Invalid or expired token." });
    }
    next(error);
  }
}

module.exports = { protect };