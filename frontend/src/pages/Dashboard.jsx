import { useEffect, useState } from 'react'
import {
  BarChart2,
  Briefcase,
  Star,
  TrendingUp,
  CheckCircle2,
  XCircle,
  Calendar,
  Trophy,
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts'
import { applicationsApi } from '../services/api'

const STATUS_CONFIG = {
  queued: { label: 'Queued', color: 'bg-gray-100 text-gray-700', hex: '#6b7280' },
  applied: { label: 'Applied', color: 'bg-blue-100 text-blue-700', hex: '#3b82f6' },
  rejected: { label: 'Rejected', color: 'bg-red-100 text-red-700', hex: '#ef4444' },
  interview: { label: 'Interview', color: 'bg-yellow-100 text-yellow-700', hex: '#f59e0b' },
  offer: { label: 'Offer 🎉', color: 'bg-green-100 text-green-700', hex: '#10b981' },
  withdrawn: { label: 'Withdrawn', color: 'bg-gray-100 text-gray-500', hex: '#9ca3af' },
}

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [recent, setRecent] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      applicationsApi.stats(),
      applicationsApi.list({ limit: 5 }),
    ]).then(([statsRes, recentRes]) => {
      setStats(statsRes.data)
      setRecent(recentRes.data)
    }).finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-600" />
      </div>
    )
  }

  const chartData = Object.entries(stats?.by_status || {}).map(([status, count]) => ({
    name: STATUS_CONFIG[status]?.label || status,
    count,
    hex: STATUS_CONFIG[status]?.hex || '#6b7280',
  }))

  const kpis = [
    {
      label: 'Total Applications',
      value: stats?.total || 0,
      icon: Briefcase,
      color: 'text-brand-600',
      bg: 'bg-brand-50',
    },
    {
      label: 'Response Rate',
      value: `${stats?.response_rate || 0}%`,
      icon: TrendingUp,
      color: 'text-yellow-600',
      bg: 'bg-yellow-50',
    },
    {
      label: 'Interview Rate',
      value: `${stats?.interview_rate || 0}%`,
      icon: Calendar,
      color: 'text-purple-600',
      bg: 'bg-purple-50',
    },
    {
      label: 'Offer Rate',
      value: `${stats?.offer_rate || 0}%`,
      icon: Trophy,
      color: 'text-green-600',
      bg: 'bg-green-50',
    },
  ]

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 text-sm mt-1">Your job search at a glance</p>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className="card flex items-center gap-4">
            <div className={`${bg} ${color} p-3 rounded-xl`}>
              <Icon size={20} />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{value}</p>
              <p className="text-xs text-gray-500">{label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Chart + Recent */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Status chart */}
        <div className="card">
          <h2 className="text-base font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <BarChart2 size={16} />
            Applications by Status
          </h2>
          {chartData.length === 0 ? (
            <p className="text-sm text-gray-400 text-center py-8">No applications yet</p>
          ) : (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {chartData.map((entry, index) => (
                    <Cell key={index} fill={entry.hex} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Recent applications */}
        <div className="card">
          <h2 className="text-base font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <Star size={16} />
            Recent Applications
          </h2>
          {recent.length === 0 ? (
            <p className="text-sm text-gray-400 text-center py-8">
              No applications yet. Start by searching for jobs!
            </p>
          ) : (
            <ul className="divide-y divide-gray-100">
              {recent.map((app) => (
                <li key={app.id} className="py-3 flex items-center justify-between gap-3">
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium text-gray-900 truncate">
                      {app.job?.title || 'Unknown Job'}
                    </p>
                    <p className="text-xs text-gray-500 truncate">{app.job?.company}</p>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    {app.match_score != null && (
                      <span className="text-xs font-semibold text-brand-600">
                        {app.match_score.toFixed(0)}%
                      </span>
                    )}
                    <span
                      className={`badge ${STATUS_CONFIG[app.status]?.color || 'bg-gray-100 text-gray-700'}`}
                    >
                      {STATUS_CONFIG[app.status]?.label || app.status}
                    </span>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}
