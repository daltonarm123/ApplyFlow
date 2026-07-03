import { useEffect, useState } from 'react'
import { Briefcase, Filter, ExternalLink, Trash2, ChevronDown } from 'lucide-react'
import { applicationsApi } from '../services/api'

const STATUS_OPTIONS = ['all', 'queued', 'applied', 'rejected', 'interview', 'offer', 'withdrawn']

const STATUS_CONFIG = {
  queued: 'bg-gray-100 text-gray-700',
  applied: 'bg-blue-100 text-blue-700',
  rejected: 'bg-red-100 text-red-700',
  interview: 'bg-yellow-100 text-yellow-800',
  offer: 'bg-green-100 text-green-700',
  withdrawn: 'bg-gray-100 text-gray-400',
}

export default function Applications() {
  const [applications, setApplications] = useState([])
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(true)
  const [updating, setUpdating] = useState(null)

  const load = async () => {
    setLoading(true)
    try {
      const res = await applicationsApi.list({ status: filter === 'all' ? undefined : filter })
      setApplications(res.data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [filter])

  const handleStatusChange = async (id, newStatus) => {
    setUpdating(id)
    try {
      const res = await applicationsApi.update(id, { status: newStatus })
      setApplications((prev) => prev.map((a) => (a.id === id ? res.data : a)))
    } finally {
      setUpdating(null)
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('Remove this application?')) return
    await applicationsApi.delete(id)
    setApplications((prev) => prev.filter((a) => a.id !== id))
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Applications</h1>
          <p className="text-gray-500 text-sm mt-1">Track every job you've queued or applied to</p>
        </div>
      </div>

      {/* Filter tabs */}
      <div className="flex gap-1 flex-wrap">
        {STATUS_OPTIONS.map((s) => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            className={`px-3 py-1.5 rounded-full text-xs font-medium transition-colors ${
              filter === s
                ? 'bg-brand-600 text-white'
                : 'bg-white text-gray-600 ring-1 ring-gray-200 hover:bg-gray-50'
            }`}
          >
            {s.charAt(0).toUpperCase() + s.slice(1)}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-600" />
        </div>
      ) : applications.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <Briefcase size={40} className="mx-auto mb-3 opacity-50" />
          <p>No applications found. Search for jobs and start applying!</p>
        </div>
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wide">
                  Job
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wide">
                  Match
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wide">
                  Status
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wide">
                  Applied
                </th>
                <th className="px-4 py-3" />
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {applications.map((app) => (
                <tr key={app.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3">
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        {app.job?.title || 'Unknown'}
                      </p>
                      <p className="text-xs text-gray-500">{app.job?.company}</p>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    {app.match_score != null ? (
                      <span
                        className={`text-xs font-bold ${
                          app.match_score >= 80
                            ? 'text-green-600'
                            : app.match_score >= 60
                            ? 'text-yellow-600'
                            : 'text-red-500'
                        }`}
                      >
                        {app.match_score.toFixed(0)}%
                      </span>
                    ) : (
                      <span className="text-xs text-gray-400">—</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    <select
                      value={app.status}
                      onChange={(e) => handleStatusChange(app.id, e.target.value)}
                      disabled={updating === app.id}
                      className={`text-xs font-medium rounded-full px-2 py-1 border-0 cursor-pointer ${
                        STATUS_CONFIG[app.status] || 'bg-gray-100 text-gray-700'
                      }`}
                    >
                      {STATUS_OPTIONS.filter((s) => s !== 'all').map((s) => (
                        <option key={s} value={s}>
                          {s.charAt(0).toUpperCase() + s.slice(1)}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3 text-xs text-gray-500">
                    {app.applied_at
                      ? new Date(app.applied_at).toLocaleDateString()
                      : '—'}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2 justify-end">
                      {app.job?.apply_url && (
                        <a
                          href={app.job.apply_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-gray-400 hover:text-brand-600 transition-colors"
                          title="Open job listing"
                        >
                          <ExternalLink size={14} />
                        </a>
                      )}
                      <button
                        onClick={() => handleDelete(app.id)}
                        className="text-gray-400 hover:text-red-500 transition-colors"
                        title="Remove"
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
