const cron = require('node-cron');
const { PrismaClient } = require('@prisma/client');
const { sendEmail } = require('../utils/email');
const { createNotification } = require('../controllers/notificationController');

const prisma = new PrismaClient();

const runFollowUpSweep = async ({
  prismaClient = prisma,
  sendEmailFn = sendEmail,
  notifyFn = createNotification,
  now = new Date(),
} = {}) => {
  const sevenDaysAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);

  const applicationsNeedingReminder = await prismaClient.application.findMany({
    where: {
      status: 'Applied',
      appliedDate: {
        lte: sevenDaysAgo,
      },
      reminders: {
        none: {
          type: 'FOLLOW_UP',
        },
      },
    },
    include: {
      user: true,
    },
  });

  let sentCount = 0;
  for (const app of applicationsNeedingReminder) {
    const subject = `Action Required: Follow up with ${app.company}`;
    const text = `Hi ${app.user.name},\n\nIt has been 7 days since you applied for the ${app.role} position at ${app.company}. It's time to send a polite follow-up email to the recruiter!\n\nGood luck!`;

    const emailSent = await sendEmailFn(app.user.email, subject, text);
    if (emailSent) {
      await prismaClient.reminder.create({
        data: {
          applicationId: app.id,
          userId: app.userId,
          type: 'FOLLOW_UP',
          sentAt: now,
        },
      });
      await notifyFn(
        app.userId,
        'INFO',
        `Follow-up reminder sent to your email for ${app.company}. Time to reach out!`
      );
      sentCount += 1;
    }
  }

  return { checked: applicationsNeedingReminder.length, sent: sentCount };
};

const startCronJobs = () => {
  cron.schedule('0 8 * * *', async () => {
    console.log('Running Daily Check: Searching for applications that need follow-up...');
    try {
      const result = await runFollowUpSweep();
      console.log(`Follow-up sweep complete: checked=${result.checked}, sent=${result.sent}`);
    } catch (error) {
      console.error('Error running reminder cron job:', error.message);
    }
  });
  console.log('Background Cron Jobs have been successfully initialized.');
};

module.exports = { startCronJobs, runFollowUpSweep };
