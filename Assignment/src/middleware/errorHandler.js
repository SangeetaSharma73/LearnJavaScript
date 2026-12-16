function notFound(req, res) {
  res.status(404).json({
    success: false,
    message: `Route not found: ${req.method} ${req.originalUrl}`
  });
}

function errorHandler(err, req, res, next) {
  console.error(err);

  if (err.code === 11000) {
    return res.status(409).json({ success: false, message: "An account with this email already exists." });
  }

  if (err.name === "CastError") {
    return res.status(400).json({ success: false, message: "Invalid resource ID." });
  }

  const statusCode = err.statusCode || 500;
  res.status(statusCode).json({
    success: false,
    message: statusCode === 500 ? "Internal server error" : err.message
  });
}

module.exports = { notFound, errorHandler };