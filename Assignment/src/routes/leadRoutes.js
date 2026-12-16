const express = require("express");
const { body } = require("express-validator");
const {
  createPublicEnquiry,
  getPublicLeads,
  getMyLeads,
  claimLead
} = require("../controllers/leadController");
const { protect } = require("../middleware/auth");
const validate = require("../middleware/validate");

const router = express.Router();

// Public endpoint: prospective clients do not need an account.
router.post(
  "/",
  [
    body("name").trim().isLength({ min: 2, max: 100 }).withMessage("Name must be 2 to 100 characters."),
    body("email").trim().isEmail().withMessage("Provide a valid email address."),
    body("phone").optional({ values: "falsy" }).trim().isLength({ max: 30 }),
    body("courseInterest").trim().isLength({ min: 2, max: 120 }).withMessage("Course interest is required."),
    body("message").optional({ values: "falsy" }).trim().isLength({ max: 2000 })
  ],
  validate,
  createPublicEnquiry
);

// All routes below require a logged-in employee.
router.get("/public", protect, getPublicLeads);
router.get("/my-leads", protect, getMyLeads);
router.patch("/:id/claim", protect, claimLead);

module.exports = router;