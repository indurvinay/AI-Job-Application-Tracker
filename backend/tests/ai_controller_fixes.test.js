const test = require('node:test');
const assert = require('node:assert/strict');
const axios = require('axios');
const prismaPkg = require('@prisma/client');

const mockRes = () => {
  const res = { statusCode: 200, body: null };
  res.status = (c) => { res.statusCode = c; return res; };
  res.json = (b) => { res.body = b; return res; };
  return res;
};

function loadControllerWithMocks({ axiosPostImpl, prismaUserFindUniqueImpl, notifyImpl }) {
  // Patch axios.post and PrismaClient before loading fresh aiController
  const origPost = axios.post;
  const origPrismaClient = prismaPkg.PrismaClient;
  const notifPath = require.resolve('../src/controllers/notificationController');
  const mailerPath = require.resolve('../src/utils/mailer');
  const ctrlPath = require.resolve('../src/controllers/aiController');

  const origNotifCache = require.cache[notifPath];
  const origMailerCache = require.cache[mailerPath];
  delete require.cache[ctrlPath];

  axios.post = axiosPostImpl;
  prismaPkg.PrismaClient = function MockPrisma() {
    this.user = { findUnique: prismaUserFindUniqueImpl };
    this.application = {
      findUnique: async () => null,
      update: async () => ({}),
    };
  };
  require.cache[notifPath] = {
    id: notifPath,
    filename: notifPath,
    loaded: true,
    exports: { createNotification: notifyImpl || (async () => {}) },
  };
  require.cache[mailerPath] = {
    id: mailerPath,
    filename: mailerPath,
    loaded: true,
    exports: { sendColdEmailToRecruiter: async () => ({ success: true }) },
  };

  const ctrl = require('../src/controllers/aiController');

  const restore = () => {
    axios.post = origPost;
    prismaPkg.PrismaClient = origPrismaClient;
    if (origNotifCache) require.cache[notifPath] = origNotifCache; else delete require.cache[notifPath];
    if (origMailerCache) require.cache[mailerPath] = origMailerCache; else delete require.cache[mailerPath];
    delete require.cache[ctrlPath];
  };
  return { ctrl, restore };
}

test('cover-letter, interview-prep, and cold-email return 400 when no resume is provided', async () => {
  let axiosCalled = false;
  const { ctrl, restore } = loadControllerWithMocks({
    axiosPostImpl: async () => { axiosCalled = true; return { data: {} }; },
    prismaUserFindUniqueImpl: async () => { throw new Error('Should not query DB'); },
  });
  try {
    for (const fn of [ctrl.generateCoverLetter, ctrl.generateInterviewPrep, ctrl.generateColdEmail]) {
      const req = { params: {}, userId: 1, body: { jobDescription: 'Backend Engineer', company: 'Acme', role: 'Dev' } };
      const res = mockRes();
      await fn(req, res);
      assert.equal(res.statusCode, 400);
      assert.match(res.body.error, /resume/i);
    }
    assert.equal(axiosCalled, false);
  } finally {
    restore();
  }
});

test('cover-letter, interview-prep, and cold-email forward JSON resumeText as resume_text_input', async () => {
  const seen = [];
  const { ctrl, restore } = loadControllerWithMocks({
    axiosPostImpl: async (url, formData) => {
      const raw = formData.getBuffer().toString('utf8');
      seen.push({ url, raw });
      if (url.endsWith('/cover-letter')) return { data: { cover_letter: 'Draft CL', model: 'm' } };
      if (url.endsWith('/interview-prep')) return { data: { questions: [], skills: [], linkedinTips: '', model: 'm' } };
      return { data: { email: 'Draft email', model: 'm' } };
    },
    prismaUserFindUniqueImpl: async () => { throw new Error('Must NOT query user when confirmSendEmail is false'); },
  });
  try {
    const sampleResume = 'Python engineer with 3 years experience in FastAPI and PostgreSQL.';
    const clRes = mockRes();
    await ctrl.generateCoverLetter({ params: {}, userId: 1, body: { resumeText: sampleResume, jobDescription: 'JD' } }, clRes);
    assert.equal(clRes.statusCode, 200);

    const ipRes = mockRes();
    await ctrl.generateInterviewPrep({ params: {}, userId: 1, body: { resumeText: sampleResume, jobDescription: 'JD' } }, ipRes);
    assert.equal(ipRes.statusCode, 200);

    const ceRes = mockRes();
    await ctrl.generateColdEmail({ params: {}, userId: 1, body: { resumeText: sampleResume, jobDescription: 'JD', confirmSendEmail: false } }, ceRes);
    assert.equal(ceRes.statusCode, 200);
    assert.equal(ceRes.body.emailDispatched, false);

    assert.equal(seen.length, 3);
    for (const s of seen) {
      assert.match(s.raw, /name="resume_text_input"/);
      assert.ok(s.raw.includes(sampleResume), `Missing resumeText forwarded for ${s.url}`);
    }
  } finally {
    restore();
  }
});

test('cold-email queries user only when sending and never leaks Prisma errors or stack traces', async () => {
  const prevEmailFlag = process.env.ALLOW_OUTBOUND_EMAIL;
  process.env.ALLOW_OUTBOUND_EMAIL = 'true';
  let userLookupCount = 0;

  const { ctrl, restore } = loadControllerWithMocks({
    axiosPostImpl: async () => ({ data: { email: 'Hello hiring team', model: 'm' } }),
    prismaUserFindUniqueImpl: async () => {
      userLookupCount += 1;
      const err = new Error('Invalid `prisma.user.findUnique()` invocation in /secret/path/aiController.js:260');
      err.name = 'PrismaClientInitializationError';
      err.code = 'P1001';
      throw err;
    },
  });
  try {
    // 1. Draft only -> zero DB lookup
    const draftRes = mockRes();
    await ctrl.generateColdEmail(
      { params: {}, userId: 1, body: { resumeText: 'Sample resume text', confirmSendEmail: false } },
      draftRes
    );
    assert.equal(draftRes.statusCode, 200);
    assert.equal(userLookupCount, 0);

    // 2. Confirmed send with valid email -> DB lookup runs; Prisma error must NOT leak
    const sendRes = mockRes();
    await ctrl.generateColdEmail(
      {
        params: {},
        userId: 1,
        body: {
          resumeText: 'Sample resume text',
          confirmSendEmail: true,
          recruiterEmail: 'recruiter@example.com',
        },
      },
      sendRes
    );
    assert.equal(userLookupCount, 1);
    assert.equal(sendRes.statusCode, 500);
    const serialized = JSON.stringify(sendRes.body).toLowerCase();
    assert.equal(serialized.includes('prisma'), false);
    assert.equal(serialized.includes('/secret/path'), false);
    assert.equal(serialized.includes('invocation'), false);
  } finally {
    if (prevEmailFlag === undefined) delete process.env.ALLOW_OUTBOUND_EMAIL;
    else process.env.ALLOW_OUTBOUND_EMAIL = prevEmailFlag;
    restore();
  }
});

test('cold-email multipart string confirmSendEmail="false" never sends mail or queries user', async () => {
  const prevEmailFlag = process.env.ALLOW_OUTBOUND_EMAIL;
  process.env.ALLOW_OUTBOUND_EMAIL = 'true';
  let userLookupCount = 0;

  const { ctrl, restore } = loadControllerWithMocks({
    axiosPostImpl: async () => ({ data: { email: 'Draft networking message', model: 'm' } }),
    prismaUserFindUniqueImpl: async () => {
      userLookupCount += 1;
      return { id: 1, name: 'Should Not Be Used' };
    },
  });
  try {
    for (const val of ['false', 'FALSE', '0', '', false, undefined]) {
      const res = mockRes();
      await ctrl.generateColdEmail(
        {
          params: {},
          userId: 1,
          body: {
            resumeText: 'Sample resume text for multipart boolean test.',
            recruiterEmail: 'recruiter@example.com',
            confirmSendEmail: val,
          },
        },
        res
      );
      assert.equal(res.statusCode, 200, `Unexpected status for confirmSendEmail=${String(val)}`);
      assert.equal(res.body.emailDispatched, false, `Email dispatched for confirmSendEmail=${String(val)}`);
      assert.match(res.body.message, /not sent/i);
    }
    assert.equal(userLookupCount, 0);
  } finally {
    if (prevEmailFlag === undefined) delete process.env.ALLOW_OUTBOUND_EMAIL;
    else process.env.ALLOW_OUTBOUND_EMAIL = prevEmailFlag;
    restore();
  }
});
