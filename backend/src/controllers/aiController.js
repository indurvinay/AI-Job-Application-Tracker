const axios = require('axios');
const FormData = require('form-data');
const { PrismaClient } = require('@prisma/client');
const { createNotification } = require('./notificationController');
const { sendColdEmailToRecruiter } = require('../utils/mailer');

const prisma = new PrismaClient();
const AI_SERVICE_URL = (process.env.AI_SERVICE_URL || 'http://localhost:8000').replace(/\/$/, '');
const AI_SERVICE_TIMEOUT_MS = Number.parseInt(process.env.AI_SERVICE_TIMEOUT_MS || '120000', 10);
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const parseId = (rawId) => {
  const parsed = Number.parseInt(rawId, 10);
  return Number.isInteger(parsed) && parsed > 0 ? parsed : null;
};

const verifyOwnedApplication = async (rawId, userId) => {
  const appId = parseId(rawId);
  if (!appId) return null;
  const app = await prisma.application.findUnique({ where: { id: appId } });
  if (!app || app.userId !== userId) return null;
  return app;
};

const isOutboundEmailEnabled = () => process.env.ALLOW_OUTBOUND_EMAIL === 'true';

const buildMultipart = (resumeFile, fields = {}) => {
  const formData = new FormData();
  if (resumeFile) {
    formData.append('resume', resumeFile.buffer, {
      filename: resumeFile.originalname,
      contentType: resumeFile.mimetype,
    });
  }
  for (const [key, value] of Object.entries(fields)) {
    if (value !== undefined && value !== null) {
      formData.append(key, String(value));
    }
  }
  return formData;
};

const forwardToAiService = async (path, formData) => {
  const headers = formData.getHeaders();
  if (process.env.SERVICE_API_KEY) {
    headers['X-Service-Key'] = process.env.SERVICE_API_KEY;
  }
  return axios.post(`${AI_SERVICE_URL}${path}`, formData, {
    headers,
    timeout: AI_SERVICE_TIMEOUT_MS,
  });
};

const isPrismaOrInternalError = (err) => {
  if (!err) return false;
  const name = err.name || '';
  const ctorName = err.constructor?.name || '';
  const code = typeof err.code === 'string' ? err.code : '';
  const msg = typeof err.message === 'string' ? err.message : '';
  return (
    name.includes('Prisma') ||
    ctorName.includes('Prisma') ||
    /^P\d{4}$/.test(code) ||
    msg.toLowerCase().includes('prisma.')
  );
};

const handleAiError = (res, err, context) => {
  if (isPrismaOrInternalError(err)) {
    console.error(`[DB ERROR] ${context}:`, err.name || 'Error', err.code || '');
    return res.status(500).json({ error: 'Database error while processing request.' });
  }
  const status = err.response?.status;
  const detail = err.response?.data?.detail || err.message || 'AI service request failed.';
  console.error(`[AI ERROR] ${context}:`, status || 'NO_RESPONSE', detail);
  if (status && status >= 400 && status < 500) {
    return res.status(status).json({ error: detail });
  }
  return res.status(503).json({
    error: 'AI unavailable',
    detail,
  });
};

// ============================================================
// 1. ANALYZE RESUME vs JOB DESCRIPTION (real multi-method scoring)
// ============================================================
const analyzeApplication = async (req, res) => {
  try {
    const { applicationId } = req.params;
    const { jobDescription, resumeText } = req.body || {};
    const resumeFile = req.file;

    if (!jobDescription || !jobDescription.trim()) {
      return res.status(400).json({ error: 'Job description is required.' });
    }
    if (!resumeFile && (!resumeText || !resumeText.trim())) {
      return res.status(400).json({ error: 'Please upload a PDF resume or provide resume text.' });
    }

    let ownedApp = null;
    if (applicationId) {
      ownedApp = await verifyOwnedApplication(applicationId, req.userId);
      if (!ownedApp) return res.status(404).json({ error: 'Application not found' });
    }

    const formData = buildMultipart(resumeFile, {
      job_description: jobDescription,
      resume_text_input: resumeText || '',
    });
    const pythonRes = await forwardToAiService('/analyze', formData);
    const aiData = pythonRes.data;

    let updatedApp = null;
    if (ownedApp) {
      updatedApp = await prisma.application.update({
        where: { id: ownedApp.id },
        data: {
          jobDescription,
          aiScore: typeof aiData.match_score === 'number' ? aiData.match_score : null,
          aiAnalysis: JSON.stringify(aiData),
        },
      });
      await createNotification(
        req.userId,
        'SUCCESS',
        `Resume analysis completed for ${ownedApp.company} (hybrid score: ${aiData.match_score}%).`
      );
    }

    return res.json({
      message: 'Analysis complete!',
      aiAnalysis: aiData,
      application: updatedApp,
    });
  } catch (error) {
    return handleAiError(res, error, 'analyze');
  }
};

// ============================================================
// 2. GENERATE COVER LETTER (React -> Express -> FastAPI -> model)
// ============================================================
const generateCoverLetter = async (req, res) => {
  try {
    const { applicationId } = req.params;
    const { jobDescription, tone, company, role, resumeText } = req.body || {};

    if (!req.file && (!resumeText || !resumeText.trim())) {
      return res.status(400).json({ error: 'Please upload a PDF resume or provide resume text.' });
    }

    let ownedApp = null;
    if (applicationId) {
      ownedApp = await verifyOwnedApplication(applicationId, req.userId);
      if (!ownedApp) return res.status(404).json({ error: 'Application not found' });
    }

    const formData = buildMultipart(req.file, {
      job_description: jobDescription || ownedApp?.jobDescription || '',
      company: company || ownedApp?.company || '',
      role: role || ownedApp?.role || '',
      tone: tone || 'professional',
      resume_text_input: resumeText || '',
    });

    const pythonRes = await forwardToAiService('/cover-letter', formData);
    const coverLetterText = pythonRes.data?.cover_letter;
    if (!coverLetterText) {
      return res.status(503).json({ error: 'AI unavailable', detail: 'Empty cover letter response.' });
    }

    if (ownedApp) {
      await prisma.application.update({
        where: { id: ownedApp.id },
        data: { aiCoverLetter: coverLetterText },
      });
    }

    return res.json({
      message: 'Cover letter generated.',
      coverLetter: coverLetterText,
      tone: pythonRes.data.tone || tone || 'professional',
      model: pythonRes.data.model || null,
    });
  } catch (error) {
    return handleAiError(res, error, 'cover-letter');
  }
};

// ============================================================
// 3. GENERATE INTERVIEW PREP (React -> Express -> FastAPI -> model)
// ============================================================
const generateInterviewPrep = async (req, res) => {
  try {
    const { applicationId } = req.params;
    const { jobDescription, company, role, resumeText } = req.body || {};

    if (!req.file && (!resumeText || !resumeText.trim())) {
      return res.status(400).json({ error: 'Please upload a PDF resume or provide resume text.' });
    }

    let ownedApp = null;
    if (applicationId) {
      ownedApp = await verifyOwnedApplication(applicationId, req.userId);
      if (!ownedApp) return res.status(404).json({ error: 'Application not found' });
    }

    const formData = buildMultipart(req.file, {
      job_description: jobDescription || ownedApp?.jobDescription || '',
      company: company || ownedApp?.company || '',
      role: role || ownedApp?.role || '',
      resume_text_input: resumeText || '',
    });

    const pythonRes = await forwardToAiService('/interview-prep', formData);
    const interviewData = pythonRes.data;
    if (!interviewData || !Array.isArray(interviewData.questions)) {
      return res.status(503).json({ error: 'AI unavailable', detail: 'Invalid interview prep response.' });
    }

    if (ownedApp) {
      await prisma.application.update({
        where: { id: ownedApp.id },
        data: { aiInterviewQuestions: JSON.stringify(interviewData) },
      });
    }

    return res.json({
      message: 'Interview prep generated.',
      interviewPrep: interviewData,
      model: interviewData.model || null,
    });
  } catch (error) {
    return handleAiError(res, error, 'interview-prep');
  }
};

// ============================================================
// 4. ATS FORMAT CHECKER (real weighted rule checks, zero fake fallback)
// ============================================================
const atsCheck = async (req, res) => {
  try {
    const { applicationId } = req.params;
    if (!req.file) {
      return res.status(400).json({ error: 'A PDF resume file is required.' });
    }

    let ownedApp = null;
    if (applicationId) {
      ownedApp = await verifyOwnedApplication(applicationId, req.userId);
      if (!ownedApp) return res.status(404).json({ error: 'Application not found' });
    }

    const formData = buildMultipart(req.file);
    const pythonRes = await forwardToAiService('/ats-check', formData);

    if (ownedApp) {
      await prisma.application.update({
        where: { id: ownedApp.id },
        data: { atsCheckResult: JSON.stringify(pythonRes.data) },
      });
    }

    return res.json({
      message: 'ATS check complete.',
      atsCheck: pythonRes.data,
    });
  } catch (error) {
    return handleAiError(res, error, 'ats-check');
  }
};

// ============================================================
// 5. COLD EMAIL DRAFT + OPTIONAL EXPLICITLY-CONFIRMED SEND
// ============================================================
const generateColdEmail = async (req, res) => {
  try {
    const { applicationId } = req.params;
    const { company, role, recruiterEmail, jobDescription, confirmSendEmail, resumeText } = req.body || {};

    if (!req.file && (!resumeText || !resumeText.trim())) {
      return res.status(400).json({ error: 'Please upload a PDF resume or provide resume text.' });
    }

    let ownedApp = null;
    if (applicationId) {
      ownedApp = await verifyOwnedApplication(applicationId, req.userId);
      if (!ownedApp) return res.status(404).json({ error: 'Application not found' });
    }

    const formData = buildMultipart(req.file, {
      job_description: jobDescription || ownedApp?.jobDescription || '',
      company: company || ownedApp?.company || '',
      role: role || ownedApp?.role || '',
      resume_text_input: resumeText || '',
    });

    const pythonRes = await forwardToAiService('/cold-email', formData);
    const emailText = pythonRes.data?.email;
    if (!emailText) {
      return res.status(503).json({ error: 'AI unavailable', detail: 'Empty cold email response.' });
    }

    if (ownedApp) {
      await prisma.application.update({
        where: { id: ownedApp.id },
        data: { aiColdEmail: emailText },
      });
    }

    let emailDispatched = false;
    let statusMessage = 'Cold email draft generated (not sent).';
    const wantsSend = confirmSendEmail === true || confirmSendEmail === 'true';

    if (wantsSend) {
      if (!isOutboundEmailEnabled()) {
        return res.status(403).json({
          error: 'Outbound email sending is disabled on this server.',
          email: emailText,
          coldEmail: emailText,
        });
      }
      const recipient = typeof recruiterEmail === 'string' ? recruiterEmail.trim() : '';
      if (!EMAIL_REGEX.test(recipient)) {
        return res.status(400).json({ error: 'A valid recruiter email address is required to send mail.' });
      }
      const user = await prisma.user.findUnique({ where: { id: req.userId } });
      if (!user) {
        return res.status(401).json({ error: 'Authenticated user not found.' });
      }
      const sent = await sendColdEmailToRecruiter(
        recipient,
        user.name || 'Applicant',
        company || ownedApp?.company || 'Company',
        role || ownedApp?.role || 'Role',
        emailText
      );
      if (!sent.success) {
        return res.status(502).json({ error: `Failed to send email: ${sent.error}` });
      }
      emailDispatched = true;
      statusMessage = `Cold email sent to ${recipient}.`;
    }

    try {
      await createNotification(
        req.userId,
        'INFO',
        emailDispatched
          ? `Cold email sent for ${company || ownedApp?.company || 'application'}.`
          : `Cold email draft created for ${company || ownedApp?.company || 'application'}.`
      );
    } catch (notifyErr) {
      console.error('[NOTIFY WARN] cold-email notification failed:', notifyErr.name || 'Error');
    }

    return res.json({
      message: statusMessage,
      email: emailText,
      coldEmail: emailText,
      emailDispatched,
      model: pythonRes.data.model || null,
    });
  } catch (error) {
    return handleAiError(res, error, 'cold-email');
  }
};

// ============================================================
// 6. LOG APPLICATION (honest replacement for simulated "auto-apply")
//    Does NOT submit external applications, claim submission, or invent scores.
// ============================================================
const logApplication = async (req, res) => {
  try {
    const { company, role, salary, platform, applicationLink, jobDescription, notes } = req.body || {};

    if (!company || !company.trim() || !role || !role.trim()) {
      return res.status(400).json({ error: 'Company and Role are required.' });
    }

    const application = await prisma.application.create({
      data: {
        userId: req.userId,
        company: company.trim(),
        role: role.trim(),
        salary: salary || null,
        status: 'Applied',
        applicationLink: applicationLink || null,
        jobDescription: jobDescription || null,
        aiScore: null,
        notes: notes || (platform ? `Manually logged via tracker (${platform}).` : 'Manually logged via tracker.'),
      },
    });

    await createNotification(
      req.userId,
      'SUCCESS',
      `Logged application for ${application.role} at ${application.company}.`
    );

    return res.status(201).json({
      message: `Application logged for ${application.role} at ${application.company}. No external form was submitted.`,
      application,
    });
  } catch (error) {
    console.error('Log Application Error:', error.message);
    return res.status(500).json({ error: 'Failed to log application.' });
  }
};

// ============================================================
// 7. DELETE APPLICATION (owner only)
// ============================================================
const deleteApplication = async (req, res) => {
  try {
    const ownedApp = await verifyOwnedApplication(req.params.id, req.userId);
    if (!ownedApp) {
      return res.status(404).json({ error: 'Application not found' });
    }

    await prisma.application.delete({
      where: { id: ownedApp.id },
    });

    return res.json({ message: 'Application deleted successfully' });
  } catch (error) {
    return res.status(500).json({ error: 'Failed to delete application' });
  }
};

module.exports = {
  analyzeApplication,
  generateCoverLetter,
  generateInterviewPrep,
  atsCheck,
  generateColdEmail,
  logApplication,
  deleteApplication,
};
