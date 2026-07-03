import { useState, useRef } from 'react'
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { resumesApi } from '../services/api'

export default function ResumeUpload({ onUploaded }) {
  const [dragOver, setDragOver] = useState(false)
  const [status, setStatus] = useState('idle') // idle | uploading | success | error
  const [message, setMessage] = useState('')
  const [resume, setResume] = useState(null)
  const fileRef = useRef()

  const handleFile = async (file) => {
    if (!file) return
    const allowed = ['.pdf', '.txt']
    const ext = '.' + file.name.split('.').pop().toLowerCase()
    if (!allowed.includes(ext)) {
      setStatus('error')
      setMessage('Only PDF and TXT files are supported.')
      return
    }
    setStatus('uploading')
    setMessage('Parsing resume with AI…')
    try {
      const res = await resumesApi.upload(file)
      setResume(res.data)
      setStatus('success')
      setMessage('Resume uploaded and parsed successfully!')
      onUploaded?.(res.data)
    } catch (err) {
      setStatus('error')
      setMessage(err.response?.data?.detail || 'Upload failed. Please try again.')
    }
  }

  const onDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    handleFile(e.dataTransfer.files[0])
  }

  return (
    <div className="space-y-4">
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={onDrop}
        onClick={() => fileRef.current?.click()}
        className={`relative border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors ${
          dragOver
            ? 'border-brand-500 bg-brand-50'
            : 'border-gray-300 hover:border-brand-400 hover:bg-gray-50'
        }`}
      >
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,.txt"
          className="hidden"
          onChange={(e) => handleFile(e.target.files[0])}
        />
        <Upload className="mx-auto text-gray-400 mb-3" size={36} />
        <p className="text-sm font-medium text-gray-700">
          Drop your resume here or <span className="text-brand-600">browse</span>
        </p>
        <p className="text-xs text-gray-400 mt-1">PDF or TXT — max 10 MB</p>
      </div>

      {/* Status */}
      {status === 'uploading' && (
        <div className="flex items-center gap-2 text-sm text-brand-600">
          <Loader2 size={16} className="animate-spin" />
          {message}
        </div>
      )}
      {status === 'success' && (
        <div className="flex items-center gap-2 text-sm text-green-600">
          <CheckCircle size={16} />
          {message}
        </div>
      )}
      {status === 'error' && (
        <div className="flex items-center gap-2 text-sm text-red-600">
          <AlertCircle size={16} />
          {message}
        </div>
      )}

      {/* Parsed preview */}
      {resume && (
        <div className="card mt-4 space-y-3">
          <div className="flex items-center gap-2 text-sm font-medium text-gray-700">
            <FileText size={16} />
            {resume.file_name}
          </div>
          {resume.experience_level && (
            <p className="text-xs text-gray-500">
              Experience level: <span className="font-semibold capitalize">{resume.experience_level}</span>
            </p>
          )}
          {resume.skills?.length > 0 && (
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1.5">Extracted Skills</p>
              <div className="flex flex-wrap gap-1.5">
                {resume.skills.map((s) => (
                  <span key={s} className="badge bg-brand-50 text-brand-700">{s}</span>
                ))}
              </div>
            </div>
          )}
          {resume.summary && (
            <p className="text-xs text-gray-600 italic">{resume.summary}</p>
          )}
        </div>
      )}
    </div>
  )
}
