import { useEffect, useState } from 'react'
import { FileText, Trash2, Plus, Check } from 'lucide-react'
import ResumeUpload from '../components/ResumeUpload'
import { resumesApi } from '../services/api'

export default function ResumePage() {
  const [resumes, setResumes] = useState([])
  const [loading, setLoading] = useState(true)
  const [showUpload, setShowUpload] = useState(false)

  const load = async () => {
    setLoading(true)
    try {
      const res = await resumesApi.list()
      setResumes(res.data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleUploaded = (resume) => {
    setResumes((prev) => [resume, ...prev])
    setShowUpload(false)
  }

  const handleDelete = async (id) => {
    if (!confirm('Delete this resume?')) return
    await resumesApi.delete(id)
    setResumes((prev) => prev.filter((r) => r.id !== id))
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">My Resume</h1>
          <p className="text-gray-500 text-sm mt-1">
            Upload your resume — AI extracts your skills and scores job matches
          </p>
        </div>
        <button onClick={() => setShowUpload(!showUpload)} className="btn-primary">
          <Plus size={14} />
          Upload Resume
        </button>
      </div>

      {showUpload && (
        <div className="card">
          <h2 className="text-base font-semibold text-gray-900 mb-4">Upload New Resume</h2>
          <ResumeUpload onUploaded={handleUploaded} />
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-600" />
        </div>
      ) : resumes.length === 0 ? (
        <div className="card text-center py-12 text-gray-400">
          <FileText size={40} className="mx-auto mb-3 opacity-50" />
          <p className="mb-4">No resume uploaded yet</p>
          <button onClick={() => setShowUpload(true)} className="btn-primary mx-auto">
            <Plus size={14} />
            Upload your first resume
          </button>
        </div>
      ) : (
        <div className="grid gap-4">
          {resumes.map((resume, idx) => (
            <div key={resume.id} className="card space-y-4">
              {/* Header */}
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-brand-50 flex items-center justify-center">
                    <FileText className="text-brand-600" size={20} />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <p className="text-sm font-semibold text-gray-900">{resume.file_name}</p>
                      {idx === 0 && (
                        <span className="badge bg-brand-100 text-brand-700 flex items-center gap-1">
                          <Check size={10} /> Active
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-gray-500">
                      Uploaded {new Date(resume.created_at).toLocaleDateString()}
                      {resume.experience_level && ` · ${resume.experience_level} level`}
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleDelete(resume.id)}
                  className="text-gray-400 hover:text-red-500 transition-colors p-1"
                >
                  <Trash2 size={16} />
                </button>
              </div>

              {/* Summary */}
              {resume.summary && (
                <p className="text-sm text-gray-600 italic">{resume.summary}</p>
              )}

              {/* Skills */}
              {resume.skills?.length > 0 && (
                <div>
                  <p className="text-xs font-medium text-gray-500 mb-2">Skills</p>
                  <div className="flex flex-wrap gap-1.5">
                    {resume.skills.map((skill) => (
                      <span key={skill} className="badge bg-brand-50 text-brand-700">
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Experience */}
              {resume.experience?.length > 0 && (
                <div>
                  <p className="text-xs font-medium text-gray-500 mb-2">Experience</p>
                  <div className="space-y-2">
                    {resume.experience.slice(0, 3).map((exp, i) => (
                      <div key={i} className="text-sm">
                        <span className="font-medium text-gray-800">{exp.title}</span>
                        {exp.company && (
                          <span className="text-gray-500"> @ {exp.company}</span>
                        )}
                        {(exp.start_date || exp.end_date) && (
                          <span className="text-xs text-gray-400 ml-2">
                            {exp.start_date} – {exp.is_current ? 'Present' : exp.end_date}
                          </span>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Education */}
              {resume.education?.length > 0 && (
                <div>
                  <p className="text-xs font-medium text-gray-500 mb-2">Education</p>
                  {resume.education.slice(0, 2).map((edu, i) => (
                    <p key={i} className="text-sm text-gray-700">
                      {edu.degree} in {edu.field} — {edu.institution} {edu.graduation_year && `(${edu.graduation_year})`}
                    </p>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
