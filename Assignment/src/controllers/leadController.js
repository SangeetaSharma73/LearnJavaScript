const Lead = require("../models/Lead");

async function createPublicEnquiry(req, res, next) {
  try {
    const { name, email, phone, courseInterest, message } = req.body;

    const lead = await Lead.create({
      name,
      email,
      phone,
      courseInterest,
      message
    });

    return res.status(201).json({
      success: true,
      message: "Enquiry submitted successfully",
      lead
    });
  } catch (error) {
    next(error);
  }
}

async function getPublicLeads(req, res, next) {
  try {
    const page = Math.max(parseInt(req.query.page, 10) || 1, 1);
    const limit = Math.min(Math.max(parseInt(req.query.limit, 10) || 20, 1), 100);
    const skip = (page - 1) * limit;

    const filter = { claimedBy: null };
    const [leads, total] = await Promise.all([
      Lead.find(filter)
        .sort({ createdAt: -1 })
        .skip(skip)
        .limit(limit)
        .lean(),
      Lead.countDocuments(filter)
    ]);

    return res.status(200).json({
      success: true,
      leads,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit)
      }
    });
  } catch (error) {
    next(error);
  }
}

async function getMyLeads(req, res, next) {
  try {
    const page = Math.max(parseInt(req.query.page, 10) || 1, 1);
    const limit = Math.min(Math.max(parseInt(req.query.limit, 10) || 20, 1), 100);
    const skip = (page - 1) * limit;

    const filter = { claimedBy: req.employee._id };
    const [leads, total] = await Promise.all([
      Lead.find(filter)
        .sort({ claimedAt: -1 })
        .skip(skip)
        .limit(limit)
        .lean(),
      Lead.countDocuments(filter)
    ]);

    return res.status(200).json({
      success: true,
      leads,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit)
      }
    });
  } catch (error) {
    next(error);
  }
}

async function claimLead(req, res, next) {
  try {
    // A single conditional database update makes claiming atomic.
    // If another counselor has already claimed it, this update matches nothing.
    const lead = await Lead.findOneAndUpdate(
      { _id: req.params.id, claimedBy: null },
      {
        $set: {
          claimedBy: req.employee._id,
          claimedAt: new Date()
        }
      },
      { new: true, runValidators: true }
    ).populate("claimedBy", "name email");

    if (!lead) {
      const existing = await Lead.findById(req.params.id).select("_id claimedBy");
      if (!existing) {
        return res.status(404).json({ success: false, message: "Enquiry not found." });
      }
      return res.status(409).json({
        success: false,
        message: "This enquiry has already been claimed by another counselor."
      });
    }

    return res.status(200).json({
      success: true,
      message: "Enquiry claimed successfully",
      lead
    });
  } catch (error) {
    next(error);
  }
}

module.exports = {
  createPublicEnquiry,
  getPublicLeads,
  getMyLeads,
  claimLead
};