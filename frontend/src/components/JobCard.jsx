import { MapPin, Building2, DollarSign, Clock, ExternalLink, Plus, Star } from 'lucide-react'

const SCORE_COLOR = (score) => {
  if (score >= 80) return 'text-green-600 bg-green-50'
  if (score >= 60) return 'text-yellow-600 bg-yellow-50'
  return 'text-red-600 bg-red-50'
}

const JOB_TYPE_BADGE = {
  remote: 'bg-green-100 text-green-800',
  hybrid: 'bg-blue-100 text-blue-800',
  onsite: 'bg-gray-100 text-gray-700',
  internship: 'bg-purple-100 text-purple-800',
  'full-time': 'bg-gray-100 text-gray-700',
  'part-time': 'bg-orange-100 text-orange-800',
}

export default function JobCard({ job, onApply }) {
  const score = job.match_score

  return (
    <div className="card hover:shadow-md transition-shadow flex flex-col gap-4">
      {/* Header */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <h3 className="text-base font-semibold text-gray-900 truncate">{job.title}</h3>
          <div className="flex items-center gap-1.5 mt-1 text-sm text-gray-500">
            <Building2 size={14} />
            <span>{job.company}</span>
          </div>
        </div>

        {/* Match score badge */}
        {score != null && (
          <div
            className={`flex-shrink-0 flex items-center gap-1 rounded-full px-3 py-1 text-sm font-bold ${SCORE_COLOR(score)}`}
          >
            <Star size={13} />
            {score.toFixed(0)}%
          </div>
        )}
      </div>

      {/* Meta */}
      <div className="flex flex-wrap gap-3 text-sm text-gray-500">
        {job.location && (
          <span className="flex items-center gap-1">
            <MapPin size={13} />
            {job.location}
          </span>
        )}
        {(job.salary_min || job.salary_max) && (
          <span className="flex items-center gap-1">
            <DollarSign size={13} />
            {job.salary_min ? `$${(job.salary_min / 1000).toFixed(0)}k` : ''}
            {job.salary_min && job.salary_max ? ' – ' : ''}
            {job.salary_max ? `$${(job.salary_max / 1000).toFixed(0)}k` : ''}
          </span>
        )}
        {job.posted_at && (
          <span className="flex items-center gap-1">
            <Clock size={13} />
            {new Date(job.posted_at).toLocaleDateString()}
          </span>
        )}
      </div>

      {/* Tags */}
      <div className="flex flex-wrap gap-2">
        {job.job_type && (
          <span
            className={`badge ${JOB_TYPE_BADGE[job.job_type] || 'bg-gray-100 text-gray-700'}`}
          >
            {job.job_type}
          </span>
        )}
        {(job.required_skills || []).slice(0, 4).map((skill) => (
          <span key={skill} className="badge bg-brand-50 text-brand-700">
            {skill}
          </span>
        ))}
      </div>

      {/* Description excerpt */}
      {job.description && (
        <p className="text-sm text-gray-600 line-clamp-2">{job.description}</p>
      )}

      {/* Score breakdown */}
      {score != null && (
        <div className="grid grid-cols-2 gap-2 text-xs">
          {[
            { label: 'Skills', value: job.skill_score },
            { label: 'Experience', value: job.experience_score },
            { label: 'Location', value: job.location_score },
            { label: 'Salary', value: job.salary_score },
          ]
            .filter((s) => s.value != null)
            .map(({ label, value }) => (
              <div key={label}>
                <div className="flex justify-between mb-0.5 text-gray-500">
                  <span>{label}</span>
                  <span className="font-medium">{value?.toFixed(0)}%</span>
                </div>
                <div className="h-1.5 rounded-full bg-gray-100 overflow-hidden">
                  <div
                    className={`h-full rounded-full ${
                      value >= 80
                        ? 'bg-green-400'
                        : value >= 60
                        ? 'bg-yellow-400'
                        : 'bg-red-400'
                    }`}
                    style={{ width: `${value}%` }}
                  />
                </div>
              </div>
            ))}
        </div>
      )}

      {/* Actions */}
      <div className="flex gap-2 pt-2 border-t border-gray-100">
        <button
          onClick={() => onApply?.(job)}
          className="btn-primary flex-1 justify-center"
        >
          <Plus size={14} />
          Queue Application
        </button>
        {job.apply_url && (
          <a
            href={job.apply_url}
            target="_blank"
            rel="noopener noreferrer"
            className="btn-secondary"
            title="Apply on original site"
          >
            <ExternalLink size={14} />
          </a>
        )}
      </div>
    </div>
  )
}
