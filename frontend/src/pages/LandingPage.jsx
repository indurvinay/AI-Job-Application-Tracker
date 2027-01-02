import React from 'react';
import { useNavigate } from 'react-router-dom';
import ThreeScene from '../components/ThreeScene';
import { 
  Sparkles, 
  Briefcase, 
  Zap, 
  FileCheck2, 
  ClipboardList, 
  MailCheck, 
  ArrowRight, 
  CheckCircle2, 
  Layers,
  ShieldCheck
} from 'lucide-react';

function LandingPage() {
  const navigate = useNavigate();

  const features = [
    {
      icon: Sparkles,
      title: "AI Resume Match Analyzer",
      desc: "Compare a PDF resume or pasted text against a job description using keyword overlap, TF-IDF cosine, embeddings, and optional LLM rubric scoring.",
      color: "from-indigo-500 to-purple-500"
    },
    {
      icon: ClipboardList,
      title: "Log Application",
      desc: "Record applications you submit yourself with company, role, salary, job link, description, and notes inside your personal workspace.",
      color: "from-emerald-500 to-teal-500"
    },
    {
      icon: ShieldCheck,
      title: "ATS Format Checker",
      desc: "Run deterministic rule-based PDF checks for contact details, standard section headings, length, tables, images, multi-column layouts, and unreadable scans.",
      color: "from-sky-500 to-indigo-500"
    },
    {
      icon: Layers,
      title: "Kanban Application Pipeline",
      desc: "Track and move applications across Applied, Interview, Offer, and Rejected stages with dashboard summaries and 7-day follow-up reminders.",
      color: "from-blue-500 to-cyan-500"
    },
    {
      icon: FileCheck2,
      title: "Multi-Tone Cover Letter Drafts",
      desc: "Upload a PDF resume and job description to generate editable cover letter drafts in Professional, Executive, or Startup tones.",
      color: "from-purple-500 to-pink-500"
    },
    {
      icon: Zap,
      title: "Interview Prep Guide",
      desc: "Generate 5 interview questions with STAR method tips, focus skills, and LinkedIn tips based on your uploaded PDF resume and target role.",
      color: "from-amber-500 to-rose-500"
    }
  ];

  const workflowSteps = [
    "Save job postings manually or via the Chrome extension on LinkedIn.",
    "Run deterministic ATS format checks on your uploaded PDF resume.",
    "Compare resume text against a job description across separate scoring methods.",
    "Draft cover letters, interview questions, and networking emails from your PDF resume.",
    "Track status changes across Applied, Interview, Offer, and Rejected stages.",
    "Receive scheduled 7-day follow-up reminders for Applied jobs."
  ];

  return (
    <div className="relative min-h-screen bg-gray-950 text-white overflow-hidden selection:bg-indigo-500 selection:text-white font-sans">
      {/* Ambient Particle Canvas */}
      <ThreeScene variant="hero" />

      {/* Glass Navigation Bar */}
      <nav className="relative z-20 max-w-7xl mx-auto px-6 py-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-500/30">
            <Briefcase className="w-5 h-5 text-white" />
          </div>
          <span className="text-2xl font-black bg-clip-text text-transparent bg-gradient-to-r from-white via-indigo-200 to-purple-400 tracking-tight">
            NexusJob AI
          </span>
        </div>

        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/login')}
            className="px-5 py-2 text-sm font-semibold text-gray-300 hover:text-white transition-colors"
          >
            Sign In
          </button>
          <button
            onClick={() => navigate('/register')}
            className="px-5 py-2.5 rounded-xl text-sm font-bold text-white bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 shadow-lg shadow-indigo-600/30 hover:scale-105 transition-all"
          >
            Get Started
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="relative z-10 max-w-7xl mx-auto px-6 pt-12 pb-24 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
        
        {/* Left Column: Hero Text */}
        <div className="lg:col-span-7 space-y-8">
          
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-xs font-bold shadow-inner">
            <Sparkles className="w-4 h-4 text-indigo-400" />
            <span>AI Job Application Tracker</span>
          </div>

          <h1 className="text-5xl sm:text-6xl font-black tracking-tight leading-none text-white">
            Organize Your Job Search <br />
            <span className="bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 via-purple-300 to-pink-400">
              In One Workspace.
            </span>
          </h1>

          <p className="text-lg text-gray-300 max-w-2xl font-normal leading-relaxed">
            Log applications you submit, track progress on a Kanban board, check PDF resumes against deterministic ATS rules, compare resumes with job descriptions, and draft cover letters, interview questions, and networking emails.
          </p>

          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-4 pt-2">
            <button
              onClick={() => navigate('/register')}
              className="flex items-center justify-center gap-3 px-8 py-4 rounded-2xl text-base font-bold text-white bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-500 hover:from-indigo-500 hover:to-pink-400 shadow-2xl shadow-indigo-500/40 hover:scale-105 transition-all"
            >
              Create Account <ArrowRight className="w-5 h-5" />
            </button>
            
            <button
              onClick={() => navigate('/login')}
              className="flex items-center justify-center gap-2 px-8 py-4 rounded-2xl text-base font-semibold text-gray-200 bg-gray-900/80 hover:bg-gray-800 border border-gray-800 backdrop-blur-xl transition-all"
            >
              Sign In
            </button>
          </div>

          <div className="pt-4 flex flex-wrap items-center gap-6 text-xs text-gray-400 font-medium">
            <div className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" /> Rule-Based ATS PDF Checks
            </div>
            <div className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" /> Kanban Pipeline &amp; Reminders
            </div>
            <div className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" /> Cover Letters &amp; Cold Email Drafts
            </div>
          </div>
        </div>

        {/* Right Column: Implemented Workflow Card */}
        <div className="lg:col-span-5 flex justify-center">
          <div className="relative w-full max-w-md p-6 bg-gray-900/80 rounded-3xl border border-gray-800 shadow-2xl backdrop-blur-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-gray-800 pb-3">
              <span className="text-xs font-bold text-indigo-400 flex items-center gap-1.5">
                <MailCheck className="w-4 h-4" /> Implemented Capabilities
              </span>
            </div>

            <ul className="space-y-3 text-xs text-gray-300 leading-relaxed">
              {workflowSteps.map((step, idx) => (
                <li key={idx} className="flex items-start gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{step}</span>
                </li>
              ))}
            </ul>

            <p className="pt-2 border-t border-gray-800 text-[11px] text-gray-400">
              AI-assisted drafts require an uploaded PDF resume and return an explicit unavailable message when the AI service cannot respond. Outbound email sending stays disabled unless explicitly confirmed and enabled on the server.
            </p>
          </div>
        </div>

      </main>

      {/* Feature Grid */}
      <section className="relative z-10 max-w-7xl mx-auto px-6 py-24 space-y-12 border-t border-gray-800/80">
        <div className="text-center space-y-4">
          <h2 className="text-3xl sm:text-4xl font-black text-white">
            Core <span className="text-indigo-400">Workspace</span> Features
          </h2>
          <p className="text-gray-400 max-w-2xl mx-auto text-sm font-medium">
            Built with React, Express, PostgreSQL, and a FastAPI AI service supporting manual logging, deterministic ATS checks, and explicit confirmation before sending email.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feat, idx) => {
            const Icon = feat.icon;
            return (
              <div
                key={idx}
                className="p-6 bg-gray-900/60 rounded-3xl border border-gray-800 hover:border-indigo-500/40 backdrop-blur-xl transition-all duration-300 hover:-translate-y-1 group"
              >
                <div className={`w-12 h-12 rounded-2xl bg-gradient-to-tr ${feat.color} flex items-center justify-center mb-5 shadow-lg group-hover:scale-110 transition-transform`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-lg font-bold text-white mb-2">{feat.title}</h3>
                <p className="text-xs text-gray-400 leading-relaxed">{feat.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 border-t border-gray-800/80 py-8 text-center text-xs text-gray-500 font-medium">
        © 2026 NexusJob AI Job Application Tracker. All rights reserved.
      </footer>
    </div>
  );
}

export default LandingPage;
