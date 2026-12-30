import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, ClipboardList, AlertTriangle } from 'lucide-react';
import Navbar from '../components/Navbar';
import Sidebar from '../components/Sidebar';
import API from '../services/api';

function AutoApply() {
  const navigate = useNavigate();
  const [company, setCompany] = useState('');
  const [role, setRole] = useState('');
  const [salary, setSalary] = useState('');
  const [platform, setPlatform] = useState('LinkedIn');
  const [applicationLink, setApplicationLink] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');

  const handleLogApplication = async (e) => {
    e.preventDefault();
    setStatusMessage('');
    setErrorMessage('');

    try {
      setLoading(true);
      const res = await API.post('/ai/log-application', {
        company,
        role,
        salary,
        platform,
        applicationLink,
        jobDescription,
        notes,
      });
      setStatusMessage(
        res.data.message || `Logged ${role} at ${company}. No external form was submitted.`
      );
      setCompany('');
      setRole('');
      setSalary('');
      setApplicationLink('');
      setJobDescription('');
      setNotes('');
    } catch (err) {
      setErrorMessage(err.response?.data?.error || 'Could not log application. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white font-sans selection:bg-indigo-500 selection:text-white">
      <Navbar />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 max-w-4xl mx-auto p-4 sm:p-6 lg:p-8 space-y-6">
          <button
            onClick={() => navigate('/dashboard')}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gray-900 border border-gray-800 hover:bg-gray-800 text-xs font-bold text-gray-300 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" /> Back to Dashboard
          </button>

          <div className="p-6 rounded-3xl bg-gradient-to-r from-indigo-950/60 via-purple-950/40 to-gray-900 border border-indigo-500/20 space-y-2">
            <h1 className="text-2xl sm:text-3xl font-black text-white flex items-center gap-2">
              <ClipboardList className="w-7 h-7 text-indigo-400" /> Log Application
            </h1>
            <p className="text-xs sm:text-sm text-gray-400">
              Record a job you have applied to manually so it appears on your Kanban board and 7-day follow-up tracker.
              This form does not submit external job applications or send recruiter emails.
            </p>
          </div>

          {statusMessage && (
            <div className="p-4 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs font-bold flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 shrink-0" />
              <span>{statusMessage}</span>
            </div>
          )}

          {errorMessage && (
            <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs font-bold flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 shrink-0" />
              <span>{errorMessage}</span>
            </div>
          )}

          <form onSubmit={handleLogApplication} className="p-6 rounded-3xl bg-gray-900/80 border border-gray-800 space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-xs font-bold text-gray-400 block mb-1">Company *</label>
                <input
                  type="text"
                  required
                  value={company}
                  onChange={(e) => setCompany(e.target.value)}
                  placeholder="Company name"
                  className="w-full px-3.5 py-2.5 bg-gray-950 border border-gray-800 rounded-xl text-xs text-white"
                />
              </div>
              <div>
                <label className="text-xs font-bold text-gray-400 block mb-1">Role *</label>
                <input
                  type="text"
                  required
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  placeholder="Role title"
                  className="w-full px-3.5 py-2.5 bg-gray-950 border border-gray-800 rounded-xl text-xs text-white"
                />
              </div>
              <div>
                <label className="text-xs font-bold text-gray-400 block mb-1">Source Platform</label>
                <select
                  value={platform}
                  onChange={(e) => setPlatform(e.target.value)}
                  className="w-full px-3.5 py-2.5 bg-gray-950 border border-gray-800 rounded-xl text-xs text-white"
                >
                  <option value="LinkedIn">LinkedIn</option>
                  <option value="Indeed">Indeed</option>
                  <option value="Naukri">Naukri</option>
                  <option value="Unstop">Unstop</option>
                  <option value="Company Site">Company Site</option>
                  <option value="Other">Other</option>
                </select>
              </div>
              <div>
                <label className="text-xs font-bold text-gray-400 block mb-1">Salary (Optional)</label>
                <input
                  type="text"
                  value={salary}
                  onChange={(e) => setSalary(e.target.value)}
                  placeholder="e.g. $120,000 / yr"
                  className="w-full px-3.5 py-2.5 bg-gray-950 border border-gray-800 rounded-xl text-xs text-white"
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-bold text-gray-400 block mb-1">Application Link (Optional)</label>
              <input
                type="url"
                value={applicationLink}
                onChange={(e) => setApplicationLink(e.target.value)}
                placeholder="https://..."
                className="w-full px-3.5 py-2.5 bg-gray-950 border border-gray-800 rounded-xl text-xs text-white"
              />
            </div>

            <div>
              <label className="text-xs font-bold text-gray-400 block mb-1">Job Description (Optional)</label>
              <textarea
                rows={4}
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste job description for future resume matching..."
                className="w-full p-3.5 bg-gray-950 border border-gray-800 rounded-xl text-xs text-white"
              />
            </div>

            <div>
              <label className="text-xs font-bold text-gray-400 block mb-1">Notes (Optional)</label>
              <textarea
                rows={2}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Referral name, portal ID, etc."
                className="w-full p-3.5 bg-gray-950 border border-gray-800 rounded-xl text-xs text-white"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 rounded-2xl text-xs font-bold text-white bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500"
            >
              {loading ? 'Logging...' : 'Log Application to Tracker'}
            </button>
          </form>
        </main>
      </div>
    </div>
  );
}

export default AutoApply;
