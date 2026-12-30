const express = require('express');
const router = express.Router();
const protect = require('../middleware/auth');
const upload = require('../middleware/upload');
const {
  analyzeApplication,
  generateCoverLetter,
  generateInterviewPrep,
  atsCheck,
  generateColdEmail,
  logApplication,
  deleteApplication,
} = require('../controllers/aiController');

// All AI and email routes require strict JWT authentication (rate limited in index.js)
router.post('/analyze', protect, upload.single('resume'), analyzeApplication);
router.post('/analyze/:applicationId', protect, upload.single('resume'), analyzeApplication);

router.post('/cover-letter', protect, upload.single('resume'), generateCoverLetter);
router.post('/cover-letter/:applicationId', protect, upload.single('resume'), generateCoverLetter);

router.post('/interview-prep', protect, upload.single('resume'), generateInterviewPrep);
router.post('/interview-prep/:applicationId', protect, upload.single('resume'), generateInterviewPrep);

router.post('/ats-check', protect, upload.single('resume'), atsCheck);
router.post('/ats-check/:applicationId', protect, upload.single('resume'), atsCheck);

router.post('/cold-email', protect, upload.single('resume'), generateColdEmail);
router.post('/cold-email/:applicationId', protect, upload.single('resume'), generateColdEmail);

// Honest application logging endpoint (replaces simulated auto-apply)
router.post('/log-application', protect, logApplication);

router.delete('/:id', protect, deleteApplication);

module.exports = router;
