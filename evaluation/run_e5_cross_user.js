/**
 * Isolated cross-user authorization test (NEVER touches production DATABASE_URL).
 * Injects an in-memory PrismaClient stub into require.cache so the REAL
 * applicationController.js and aiController.js ownership logic executes
 * end-to-end with zero risk to live Supabase data.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

// Point DATABASE_URL at an unreachable local port so accidental real queries can never hit prod
process.env.DATABASE_URL = 'postgresql://isolated:isolated@127.0.0.1:1/isolated_test_db';
process.env.JWT_SECRET = 'isolated_cross_user_test_secret';

const store = {
  users: [
    { id: 1, name: 'Alice', email: 'alice@example.org', password: 'hash' },
    { id: 2, name: 'Bob', email: 'bob@example.org', password: 'hash' },
  ],
  applications: [
    { id: 101, userId: 1, company: 'AliceCorp', role: 'Engineer', status: 'Applied', salary: null, notes: null },
    { id: 102, userId: 2, company: 'BobCorp', role: 'Analyst', status: 'Applied', salary: null, notes: null },
  ],
};

class MockPrismaClient {
  constructor() {
    this.application = {
      findMany: async ({ where }) => store.applications.filter((a) => a.userId === where.userId),
      findUnique: async ({ where }) => store.applications.find((a) => a.id === where.id) || null,
      update: async ({ where, data }) => {
        const idx = store.applications.findIndex((a) => a.id === where.id);
        if (idx === -1) throw new Error('Not found');
        store.applications[idx] = { ...store.applications[idx], ...data };
        return store.applications[idx];
      },
      delete: async ({ where }) => {
        const idx = store.applications.findIndex((a) => a.id === where.id);
        if (idx === -1) throw new Error('Not found');
        const [removed] = store.applications.splice(idx, 1);
        return removed;
      },
      create: async ({ data }) => {
        const nextId = Math.max(0, ...store.applications.map((a) => a.id)) + 1;
        const row = { id: nextId, ...data };
        store.applications.push(row);
        return row;
      },
    };
    this.user = {
      findUnique: async ({ where }) => store.users.find((u) => u.id === where.id || u.email === where.email) || null,
    };
    this.notification = { create: async () => ({}) };
  }
}

// Intercept @prisma/client inside backend's module graph
const prismaPkgPath = require.resolve('@prisma/client', { paths: [path.join(__dirname, '..', 'backend')] });
require.cache[prismaPkgPath] = {
  id: prismaPkgPath,
  filename: prismaPkgPath,
  loaded: true,
  exports: { PrismaClient: MockPrismaClient },
};

const appCtrl = require('../backend/src/controllers/applicationController');
const aiCtrl = require('../backend/src/controllers/aiController');

const callHandler = async (handler, req) => {
  const res = {
    statusCode: 200,
    body: null,
    status(c) { this.statusCode = c; return this; },
    json(b) { this.body = b; return this; },
  };
  await handler(req, res);
  return res;
};

(async () => {
  const checks = [];
  const record = (name, expected, actual, extra = {}) => {
    checks.push({ check: name, expected_status: expected, actual_status: actual, passed: expected === actual, ...extra });
    assert.equal(actual, expected, `${name}: expected ${expected}, got ${actual}`);
  };

  // 1. Bob lists applications -> sees ONLY Bob's (102), NOT Alice's (101)
  const listBob = await callHandler(appCtrl.getApplications, { userId: 2 });
  const onlyBob = listBob.body.length === 1 && listBob.body[0].id === 102;
  checks.push({ check: 'list_returns_only_own_apps', passed: onlyBob, count: listBob.body.length });
  assert.equal(onlyBob, true);

  // 2. Bob tries GET /api/applications/101 (Alice's) -> 404
  const getCross = await callHandler(appCtrl.getApplicationById, { userId: 2, params: { id: '101' } });
  record('cross_user_get_application', 404, getCross.statusCode);

  // 3. Bob tries PUT /api/applications/101 (Alice's) including mass-assignment userId: 2 -> 404
  const putCross = await callHandler(appCtrl.updateApplication, {
    userId: 2,
    params: { id: '101' },
    body: { company: 'Hacked', userId: 2 },
  });
  record('cross_user_put_application', 404, putCross.statusCode);
  assert.equal(store.applications.find((a) => a.id === 101).userId, 1);

  // 4. Bob tries PATCH /api/applications/101/status -> 404
  const patchCross = await callHandler(appCtrl.updateApplicationStatus, {
    userId: 2,
    params: { id: '101' },
    body: { status: 'Rejected' },
  });
  record('cross_user_patch_status', 404, patchCross.statusCode);

  // 5. Bob tries DELETE /api/applications/101 -> 404
  const delCross = await callHandler(appCtrl.deleteApplication, { userId: 2, params: { id: '101' } });
  record('cross_user_delete_application', 404, delCross.statusCode);
  assert.ok(store.applications.find((a) => a.id === 101));

  // 6. Bob tries DELETE /api/ai/101 -> 404
  const delAiCross = await callHandler(aiCtrl.deleteApplication, { userId: 2, params: { id: '101' } });
  record('cross_user_ai_delete_application', 404, delAiCross.statusCode);
  assert.ok(store.applications.find((a) => a.id === 101));

  // 7. Alice tries PUT on her OWN app with mass-assignment userId: 2 -> owner stays 1
  const putOwn = await callHandler(appCtrl.updateApplication, {
    userId: 1,
    params: { id: '101' },
    body: { company: 'AliceUpdated', userId: 2 },
  });
  record('owner_update_ignores_userId_mass_assign', 200, putOwn.statusCode);
  assert.equal(store.applications.find((a) => a.id === 101).userId, 1);
  assert.equal(store.applications.find((a) => a.id === 101).company, 'AliceUpdated');

  // 8. Invalid status rejected on createApplication -> 400
  const badStatus = await callHandler(appCtrl.createApplication, {
    userId: 1,
    body: { company: 'X', role: 'Y', status: 'APPLIED' },
  });
  record('invalid_uppercase_status_rejected', 400, badStatus.statusCode);

  // 9. Alice CAN read and delete her own app -> 200
  const getOwn = await callHandler(appCtrl.getApplicationById, { userId: 1, params: { id: '101' } });
  record('owner_get_application', 200, getOwn.statusCode);
  const delOwn = await callHandler(appCtrl.deleteApplication, { userId: 1, params: { id: '101' } });
  record('owner_delete_application', 200, delOwn.statusCode);

  const report = {
    experiment: 'E5_cross_user_isolation',
    database_mode: 'isolated in-memory PrismaClient stub (no production DB touched; local Postgres check recorded separately)',
    passed_count: checks.filter((c) => c.passed).length,
    failed_count: checks.filter((c) => !c.passed).length,
    checks,
  };
  const outPath = path.join(__dirname, '..', 'paper_evidence', 'raw', 'e5_cross_user_results.json');
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, JSON.stringify(report, null, 2), 'utf-8');
  console.log(JSON.stringify(report, null, 2));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
