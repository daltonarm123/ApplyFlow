import { useState, useCallback } from 'react'
import { Search, SlidersHorizontal, Loader2 } from 'lucide-react'
import JobCard from '../components/JobCard'
import { jobsApi, applicationsApi } from '../services/api'

const JOB_TYPES = ['', 'remote', 'hybrid', 'onsite', 'internship', 'full-time', 'part-time']
const EXPERIENCE_LEVELS = ['', 'entry', 'mid', 'senior']

export default function Jobs() {
  const [query, setQuery] = useState('')
  const [location, setLocation] = useState('')
  const [jobType, setJobType] = useState('')
  const [experienceLevel, setExperienceLevel] = useState('')
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)
  const [applyingId, setApplyingId] = useState(null)
  const [successMsg, setSuccessMsg] = useState('')

  const handleSearch = async (e) => {
    e?.preventDefault()
    setLoading(true)
    setSearched(true)
    setSuccessMsg('')
    try {
      const res = await jobsApi.search({
        query: query || 'software engineer',
        location,
        job_type: jobType || undefined,
        experience_level: experienceLevel || undefined,
        limit: 20,
      })
      setJobs(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleApply = async (job) => {
    setApplyingId(job.id)
    try {
      await applicationsApi.create({ job_id: job.id })
      setSuccessMsg(`"${job.title}" added to your application queue!`)
      setTimeout(() => setSuccessMsg(''), 4000)
    } catch (err) {
      console.error(err)
    } finally {
      setApplyingId(null)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Find Jobs</h1>
        <p className="text-gray-500 text-sm mt-1">
          AI searches and scores jobs based on your resume fit
        </p>
      </div>

      {/* Search form */}
      <form onSubmit={handleSearch} className="card space-y-4">
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-gray-700 mb-1">Job title / keywords</label>
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={15} />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Software engineer, data scientist…"
                className="input pl-9"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-700 mb-1">Location</label>
            <input
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="New York, remote…"
              className="input"
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-4 items-end">
          <div>
            <label className="block text-xs font-medium text-gray-700 mb-1">Job type</label>
            <select
              value={jobType}
              onChange={(e) => setJobType(e.target.value)}
              className="input w-40"
            >
              {JOB_TYPES.map((t) => (
                <option key={t} value={t}>{t || 'Any type'}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-700 mb-1">Experience</label>
            <select
              value={experienceLevel}
              onChange={(e) => setExperienceLevel(e.target.value)}
              className="input w-36"
            >
              {EXPERIENCE_LEVELS.map((l) => (
                <option key={l} value={l}>{l || 'Any level'}</option>
              ))}
            </select>
          </div>
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
            Search Jobs
          </button>
        </div>
      </form>

      {/* Success toast */}
      {successMsg && (
        <div className="bg-green-50 border border-green-200 text-green-700 text-sm rounded-lg px-4 py-3">
          {successMsg}
        </div>
      )}

      {/* Results */}
      {loading && (
        <div className="flex items-center justify-center py-16">
          <div className="text-center space-y-2">
            <Loader2 className="mx-auto animate-spin text-brand-600" size={32} />
            <p className="text-sm text-gray-500">Searching and scoring jobs with AI…</p>
          </div>
        </div>
      )}

      {!loading && searched && jobs.length === 0 && (
        <div className="text-center py-16 text-gray-400">
          <Search size={40} className="mx-auto mb-3 opacity-50" />
          <p>No jobs found. Try different keywords or filters.</p>
        </div>
      )}

      {!loading && jobs.length > 0 && (
        <div>
          <p className="text-sm text-gray-500 mb-4">
            Found <span className="font-semibold text-gray-900">{jobs.length}</span> jobs — sorted by AI match score
          </p>
          <div className="grid sm:grid-cols-2 xl:grid-cols-3 gap-4">
            {jobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                onApply={handleApply}
              />
            ))}
          </div>
        </div>
      )}

      {!searched && !loading && (
        <div className="text-center py-16 text-gray-400">
          <SlidersHorizontal size={40} className="mx-auto mb-3 opacity-50" />
          <p>Enter keywords and click Search to find matching jobs</p>
        </div>
      )}
    </div>
  )
}
