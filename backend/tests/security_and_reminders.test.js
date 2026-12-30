const test = require('node:test');
const assert = require('node:assert/strict');
const jwt = require('jsonwebtoken');

const protect = require('../src/middleware/auth');
const { createRateLimiter } = require('../src/middleware/rateLimit');
const { runFollowUpSweep } = require('../src/jobs/reminderCron');
const { uploadErrorHandler } = require('../src/middleware/upload');
const multer = require('multer');

const mockRes = () => {
  const res = { statusCode: 200, body: null, headers: {} };
  res.set = (k, v) => { res.headers[k] = v; return res; };
  res.status = (c) => { res.statusCode = c; return res; };
  res.json = (b) => { res.body = b; return res; };
  return res;
};

test('protect fails with 500 when JWT_SECRET is missing', () => {
  const prev = process.env.JWT_SECRET;
  delete process.env.JWT_SECRET;
  const req = { header: () => 'Bearer anything' };
  const res = mockRes();
  let nextCalled = false;
  protect(req, res, () => { nextCalled = true; });
  if (prev !== undefined) process.env.JWT_SECRET = prev;
  assert.equal(nextCalled, false);
  assert.equal(res.statusCode, 500);
});

test('protect rejects missing header, fake tokens, and invalid JWT with 401', () => {
  process.env.JWT_SECRET = 'unit_test_secret_value_not_for_prod';
  for (const hdr of [undefined, 'Bearer local-token-2026', 'Bearer demo-token-12345', 'Bearer bad.jwt.val']) {
    const req = { header: () => hdr };
    const res = mockRes();
    let nextCalled = false;
    protect(req, res, () => { nextCalled = true; });
    assert.equal(nextCalled, false, `Expected reject for header=${hdr}`);
    assert.equal(res.statusCode, 401, `Expected 401 for header=${hdr}`);
  }
});

test('protect accepts a valid signed JWT and attaches userId', () => {
  process.env.JWT_SECRET = 'unit_test_secret_value_not_for_prod';
  const token = jwt.sign({ userId: 7 }, process.env.JWT_SECRET);
  const req = { header: () => `Bearer ${token}` };
  const res = mockRes();
  let nextCalled = false;
  protect(req, res, () => { nextCalled = true; });
  assert.equal(nextCalled, true);
  assert.equal(req.userId, 7);
});

test('rate limiter returns 429 after max requests in window', () => {
  const limiter = createRateLimiter({ windowMs: 60000, max: 2 });
  const call = () => {
    const req = { headers: {}, ip: '10.0.0.1' };
    const res = mockRes();
    let nextCalled = false;
    limiter(req, res, () => { nextCalled = true; });
    return { nextCalled, statusCode: res.statusCode };
  };
  assert.deepEqual(call(), { nextCalled: true, statusCode: 200 });
  assert.deepEqual(call(), { nextCalled: true, statusCode: 200 });
  assert.deepEqual(call(), { nextCalled: false, statusCode: 429 });
});

test('reminder sweep sends once after 7 days and skips duplicates', async () => {
  const fixedNow = new Date('2026-12-30T08:00:00Z');
  const reminders = [];
  const emailsSent = [];
  const notifications = [];

  const apps = [
    {
      id: 1,
      userId: 10,
      company: 'Acme',
      role: 'Engineer',
      status: 'Applied',
      appliedDate: new Date('2026-12-20T08:00:00Z'), // 10 days old -> eligible
      user: { name: 'Tester', email: 'tester@example.com' },
    },
    {
      id: 2,
      userId: 10,
      company: 'RecentCo',
      role: 'Engineer',
      status: 'Applied',
      appliedDate: new Date('2026-12-27T08:00:00Z'), // 3 days old -> not eligible
      user: { name: 'Tester', email: 'tester@example.com' },
    },
    {
      id: 3,
      userId: 10,
      company: 'InterviewCo',
      role: 'Engineer',
      status: 'Interview', // wrong status -> not eligible
      appliedDate: new Date('2026-12-15T08:00:00Z'),
      user: { name: 'Tester', email: 'tester@example.com' },
    },
  ];

  const prismaMock = {
    application: {
      findMany: async ({ where }) =>
        apps.filter((a) => {
          const hasFollowUp = reminders.some((r) => r.applicationId === a.id && r.type === 'FOLLOW_UP');
          return a.status === where.status && a.appliedDate <= where.appliedDate.lte && !hasFollowUp;
        }),
    },
    reminder: {
      create: async ({ data }) => {
        reminders.push(data);
        return data;
      },
    },
  };

  const first = await runFollowUpSweep({
    prismaClient: prismaMock,
    sendEmailFn: async (to, subject) => { emailsSent.push({ to, subject }); return true; },
    notifyFn: async (userId, type, message) => { notifications.push({ userId, type, message }); },
    now: fixedNow,
  });
  assert.deepEqual(first, { checked: 1, sent: 1 });
  assert.equal(emailsSent.length, 1);
  assert.equal(reminders.length, 1);
  assert.equal(notifications.length, 1);

  // Re-running on the same date must not send a duplicate reminder
  const second = await runFollowUpSweep({
    prismaClient: prismaMock,
    sendEmailFn: async () => { emailsSent.push({}); return true; },
    notifyFn: async () => { notifications.push({}); },
    now: fixedNow,
  });
  assert.deepEqual(second, { checked: 0, sent: 0 });
  assert.equal(emailsSent.length, 1);
  assert.equal(reminders.length, 1);
});

test('uploadErrorHandler returns 413 for oversized PDF and 400 for non-PDF (never 500)', () => {
  const sizeErr = new multer.MulterError('LIMIT_FILE_SIZE');
  const resSize = mockRes();
  let nextCalled = false;
  uploadErrorHandler(sizeErr, {}, resSize, () => { nextCalled = true; });
  assert.equal(nextCalled, false);
  assert.equal(resSize.statusCode, 413);

  const typeErr = new Error('Only PDF files are allowed!');
  typeErr.code = 'INVALID_FILE_TYPE';
  const resType = mockRes();
  uploadErrorHandler(typeErr, {}, resType, () => { nextCalled = true; });
  assert.equal(nextCalled, false);
  assert.equal(resType.statusCode, 400);

  const corsErr = new Error('Origin not allowed by CORS policy');
  const resCors = mockRes();
  uploadErrorHandler(corsErr, {}, resCors, () => { nextCalled = true; });
  assert.equal(nextCalled, false);
  assert.equal(resCors.statusCode, 403);
});
