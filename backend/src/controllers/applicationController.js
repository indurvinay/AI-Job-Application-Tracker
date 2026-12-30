const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

const VALID_STATUSES = new Set(['Applied', 'Interview', 'Offer', 'Rejected']);
const ALLOWED_UPDATE_FIELDS = [
  'company',
  'role',
  'status',
  'salary',
  'notes',
  'jobDescription',
  'resumeUrl',
  'applicationLink',
  'followUpDate',
];

const parseId = (rawId) => {
  const parsed = Number.parseInt(rawId, 10);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : null;
};

// 1. CREATE an application
const createApplication = async (req, res) => {
  try {
    const { company, role, status, salary, notes, jobDescription, applicationLink, aiScore, aiAnalysis } = req.body || {};

    if (!company || !role) {
      return res.status(400).json({ error: 'Company and Role are required.' });
    }

    if (status !== undefined && status !== null && status !== '' && !VALID_STATUSES.has(status)) {
      return res.status(400).json({ error: 'Invalid status value. Allowed: Applied, Interview, Offer, Rejected.' });
    }
    const safeStatus = status || 'Applied';

    const application = await prisma.application.create({
      data: {
        company,
        role,
        status: safeStatus,
        salary: salary || null,
        notes: notes || null,
        jobDescription: jobDescription || null,
        applicationLink: applicationLink || null,
        aiScore: aiScore ? Number.parseInt(aiScore, 10) : null,
        aiAnalysis: aiAnalysis ? (typeof aiAnalysis === 'string' ? aiAnalysis : JSON.stringify(aiAnalysis)) : null,
        userId: req.userId,
      },
    });

    return res.status(201).json(application);
  } catch (error) {
    console.error('Create Application Error:', error.message);
    return res.status(500).json({ error: 'Failed to create application' });
  }
};

// 2. GET ALL applications for the logged-in user
const getApplications = async (req, res) => {
  try {
    const applications = await prisma.application.findMany({
      where: { userId: req.userId },
      orderBy: { createdAt: 'desc' },
    });
    return res.json(applications);
  } catch (error) {
    console.error('Get Applications Error:', error.message);
    return res.status(500).json({ error: 'Failed to fetch applications' });
  }
};

// 3. GET A SINGLE application (owner only)
const getApplicationById = async (req, res) => {
  try {
    const appId = parseId(req.params.id);
    if (!appId) {
      return res.status(400).json({ error: 'Invalid application ID.' });
    }

    const application = await prisma.application.findUnique({
      where: { id: appId },
    });

    if (!application || application.userId !== req.userId) {
      return res.status(404).json({ error: 'Application not found' });
    }

    return res.json(application);
  } catch (error) {
    console.error('Get Application By ID Error:', error.message);
    return res.status(500).json({ error: 'Failed to fetch application' });
  }
};

// 4. UPDATE an application (owner only, allowlisted fields)
const updateApplication = async (req, res) => {
  try {
    const appId = parseId(req.params.id);
    if (!appId) {
      return res.status(400).json({ error: 'Invalid application ID.' });
    }

    const existing = await prisma.application.findUnique({ where: { id: appId } });
    if (!existing || existing.userId !== req.userId) {
      return res.status(404).json({ error: 'Application not found' });
    }

    const updateData = {};
    for (const field of ALLOWED_UPDATE_FIELDS) {
      if (Object.prototype.hasOwnProperty.call(req.body || {}, field)) {
        if (field === 'status' && !VALID_STATUSES.has(req.body[field])) {
          return res.status(400).json({ error: 'Invalid status value.' });
        }
        updateData[field] = req.body[field];
      }
    }

    const application = await prisma.application.update({
      where: { id: appId },
      data: updateData,
    });

    return res.json(application);
  } catch (error) {
    console.error('Update Application Error:', error.message);
    return res.status(500).json({ error: 'Failed to update application' });
  }
};

// 5. UPDATE ONLY STATUS (owner only)
const updateApplicationStatus = async (req, res) => {
  try {
    const appId = parseId(req.params.id);
    if (!appId) {
      return res.status(400).json({ error: 'Invalid application ID.' });
    }

    const { status } = req.body || {};
    if (!VALID_STATUSES.has(status)) {
      return res.status(400).json({ error: 'Invalid status value.' });
    }

    const existing = await prisma.application.findUnique({ where: { id: appId } });
    if (!existing || existing.userId !== req.userId) {
      return res.status(404).json({ error: 'Application not found' });
    }

    const application = await prisma.application.update({
      where: { id: appId },
      data: { status },
    });

    return res.json(application);
  } catch (error) {
    console.error('Update Status Error:', error.message);
    return res.status(500).json({ error: 'Failed to update status' });
  }
};

// 6. DELETE an application (owner only)
const deleteApplication = async (req, res) => {
  try {
    const appId = parseId(req.params.id);
    if (!appId) {
      return res.status(400).json({ error: 'Invalid application ID.' });
    }

    const existing = await prisma.application.findUnique({ where: { id: appId } });
    if (!existing || existing.userId !== req.userId) {
      return res.status(404).json({ error: 'Application not found' });
    }

    await prisma.application.delete({ where: { id: appId } });
    return res.json({ message: 'Application deleted successfully' });
  } catch (error) {
    console.error('Delete Application Error:', error.message);
    return res.status(500).json({ error: 'Failed to delete application' });
  }
};

module.exports = {
  createApplication,
  getApplications,
  getApplicationById,
  updateApplication,
  updateApplicationStatus,
  deleteApplication,
};
