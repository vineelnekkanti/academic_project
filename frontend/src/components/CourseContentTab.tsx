import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { contentApi } from '@/services/api'
import type { CourseSection, CourseTemplate } from '@/types'

interface Props {
  courseId: string
  isProfessor: boolean
  language?: string
}

type SetupMode = 'template' | 'upload' | 'ai'

type OutlineSection = {
  title: string
  description?: string
  lessons: { title: string; description?: string; estimated_minutes?: number; blocks?: unknown[] }[]
}

type UploadedFile = {
  name: string
  size: number
  status: 'pending' | 'processing' | 'done' | 'error'
  preview?: OutlineSection[]
}

export default function CourseContentTab({ courseId, isProfessor, language }: Props) {
  const [sections, setSections] = useState<CourseSection[]>([])
  const [templates, setTemplates] = useState<CourseTemplate[]>([])
  const [loading, setLoading] = useState(true)
  const [showSetup, setShowSetup] = useState(false)
  const [setupMode, setSetupMode] = useState<SetupMode>('template')

  // Template mode
  const [selectedTemplate, setSelectedTemplate] = useState<string>('none')

  // Upload mode
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([])
  const [dragOver, setDragOver] = useState(false)
  const [uploadPreview, setUploadPreview] = useState<{ sections: OutlineSection[] } | null>(null)
  const [uploading, setUploading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  // AI mode
  const [topic, setTopic] = useState('')
  const [level, setLevel] = useState('beginner')
  const [weeks, setWeeks] = useState(4)
  const [generatedOutline, setGeneratedOutline] = useState<{ sections: OutlineSection[] } | null>(null)
  const [outlineSource, setOutlineSource] = useState<string>('')
  const [generating, setGenerating] = useState(false)
  const [genMsg, setGenMsg] = useState<string | null>(null)

  // Applying
  const [applying, setApplying] = useState(false)

  // Manual section/lesson
  const [showAddSection, setShowAddSection] = useState(false)
  const [newSectionTitle, setNewSectionTitle] = useState('')
  const [addingSection, setAddingSection] = useState(false)
  const [addingLessonToSection, setAddingLessonToSection] = useState<string | null>(null)
  const [newLessonTitle, setNewLessonTitle] = useState('')

  const load = () => {
    setLoading(true)
    contentApi.sections(courseId)
      .then((r) => setSections(r.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
    if (isProfessor) {
      contentApi.templates().then((r) => setTemplates(r.data)).catch(() => {})
    }
  }, [courseId, isProfessor])

  // ── Template flow ──────────────────────────────────────────────────────────

  const handleApplyTemplate = async () => {
    if (selectedTemplate === 'none') return
    setApplying(true)
    try {
      const res = await contentApi.generateOutline(courseId, {
        topic: 'Programming',
        level,
        weeks,
        language: language ?? 'python',
        template_id: selectedTemplate,
      })
      await contentApi.applyOutline(courseId, res.data.outline as { sections: OutlineSection[] })
      setShowSetup(false)
      load()
    } catch {
      setGenMsg('Failed to apply template.')
    } finally {
      setApplying(false)
    }
  }

  // ── File upload flow ───────────────────────────────────────────────────────

  const handleFiles = async (files: FileList | null) => {
    if (!files || files.length === 0) return
    const file = files[0]
    const ext = file.name.split('.').pop()?.toLowerCase()
    if (!['py', 'rmd', 'md', 'ipynb'].includes(ext ?? '')) {
      alert('Only .py, .rmd, .md, or .ipynb files are supported.')
      return
    }
    const uf: UploadedFile = { name: file.name, size: file.size, status: 'processing' }
    setUploadedFiles([uf])
    setUploading(true)
    try {
      const res = await contentApi.uploadContent(courseId, file)
      uf.status = 'done'
      uf.preview = res.data.sections as unknown as OutlineSection[]
      setUploadedFiles([{ ...uf }])
      setUploadPreview(res.data as unknown as { sections: OutlineSection[] })
    } catch {
      uf.status = 'error'
      setUploadedFiles([{ ...uf }])
    } finally {
      setUploading(false)
    }
  }

  const handleApplyUpload = async () => {
    if (!uploadPreview) return
    setApplying(true)
    try {
      await contentApi.applyOutline(courseId, uploadPreview)
      setShowSetup(false)
      setUploadedFiles([])
      setUploadPreview(null)
      load()
    } catch {
      setGenMsg('Failed to apply uploaded content.')
    } finally {
      setApplying(false)
    }
  }

  // ── AI generate flow ───────────────────────────────────────────────────────

  const handleGenerate = async () => {
    setGenerating(true)
    setGenMsg(null)
    try {
      const res = await contentApi.generateOutline(courseId, {
        topic: topic || 'Programming',
        level,
        weeks,
        language: language ?? 'python',
      })
      setGeneratedOutline(res.data.outline as { sections: OutlineSection[] })
      setOutlineSource(res.data.source)
    } catch {
      setGenMsg('Could not generate outline.')
    } finally {
      setGenerating(false)
    }
  }

  const handleApplyAI = async () => {
    if (!generatedOutline) return
    setApplying(true)
    try {
      await contentApi.applyOutline(courseId, generatedOutline)
      setGeneratedOutline(null)
      setShowSetup(false)
      load()
    } catch {
      setGenMsg('Failed to apply outline.')
    } finally {
      setApplying(false)
    }
  }

  // ── Manual section/lesson ──────────────────────────────────────────────────

  const handleAddSection = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newSectionTitle.trim()) return
    setAddingSection(true)
    try {
      await contentApi.createSection(courseId, { title: newSectionTitle })
      setNewSectionTitle('')
      setShowAddSection(false)
      load()
    } finally {
      setAddingSection(false)
    }
  }

  const handleAddLesson = async (sectionId: string) => {
    if (!newLessonTitle.trim()) return
    try {
      await contentApi.createLesson(sectionId, { title: newLessonTitle })
      setNewLessonTitle('')
      setAddingLessonToSection(null)
      load()
    } catch {}
  }

  const handleDeleteSection = async (sectionId: string) => {
    if (!confirm('Delete this section and all its lessons?')) return
    await contentApi.deleteSection(sectionId)
    load()
  }

  const handleDeleteLesson = async (lessonId: string) => {
    if (!confirm('Delete this lesson?')) return
    await contentApi.deleteLesson(lessonId)
    load()
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="w-8 h-8 border-2 border-violet-600 border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  const modeBtn = (m: SetupMode, emoji: string, label: string, desc: string) => (
    <button
      onClick={() => setSetupMode(m)}
      className={`flex-1 flex flex-col items-center gap-2 p-5 rounded-2xl border-2 transition-all text-center ${
        setupMode === m
          ? 'border-violet-500 bg-violet-50 text-violet-700'
          : 'border-gray-200 bg-white text-gray-600 hover:border-violet-300 hover:bg-violet-50/50'
      }`}
    >
      <span className="text-2xl">{emoji}</span>
      <div>
        <div className="font-bold text-sm">{label}</div>
        <div className="text-xs opacity-70 mt-0.5">{desc}</div>
      </div>
    </button>
  )

  return (
    <div className="space-y-5">
      {/* Professor toolbar */}
      {isProfessor && (
        <div className="flex items-center gap-3 flex-wrap">
          <button
            onClick={() => setShowSetup(!showSetup)}
            className="text-white px-5 py-2.5 rounded-xl text-sm font-bold shadow-lg hover:opacity-90 transition-all flex items-center gap-2"
            style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
          >
            ✨ {sections.length > 0 ? 'Rebuild Content' : 'Set Up Content'}
          </button>
          <button
            onClick={() => setShowAddSection(!showAddSection)}
            className="border-2 border-violet-300 text-violet-700 px-4 py-2.5 rounded-xl text-sm font-semibold hover:bg-violet-50 transition-all"
          >
            + Add Section
          </button>
        </div>
      )}

      {/* Setup panel */}
      {isProfessor && showSetup && (
        <div className="bg-white border border-gray-100 rounded-2xl p-6 shadow-sm space-y-5">
          <div>
            <h3 className="font-bold text-gray-800 text-lg">Set up course content</h3>
            <p className="text-sm text-gray-500 mt-0.5">Choose how you want to build your curriculum.</p>
          </div>

          {/* Mode selector */}
          <div className="flex gap-3">
            {modeBtn('template', '📚', 'Templates', 'Start from a curated outline')}
            {modeBtn('upload', '⬆️', 'Upload Files', '.py .rmd .md → lessons')}
            {modeBtn('ai', '✨', 'AI Generate', 'Describe and auto-build')}
          </div>

          {/* Template mode */}
          {setupMode === 'template' && (
            <div className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {templates.map((t) => (
                  <button
                    key={t.id}
                    onClick={() => setSelectedTemplate(t.id)}
                    className={`p-4 rounded-xl border-2 text-left transition-all ${
                      selectedTemplate === t.id
                        ? 'border-violet-500 bg-violet-50'
                        : 'border-gray-200 bg-gray-50 hover:border-violet-300'
                    }`}
                  >
                    <div className="font-semibold text-sm text-gray-800">{t.title}</div>
                    <div className="text-xs text-gray-500 mt-0.5 capitalize">{t.level} · {t.section_count} weeks</div>
                    {t.description && <div className="text-xs text-gray-400 mt-1 line-clamp-2">{t.description}</div>}
                  </button>
                ))}
                {templates.length === 0 && (
                  <p className="text-gray-400 text-sm col-span-2">No templates available.</p>
                )}
              </div>
              {genMsg && <p className="text-red-600 text-sm">{genMsg}</p>}
              <button
                onClick={handleApplyTemplate}
                disabled={applying || selectedTemplate === 'none'}
                className="text-white px-5 py-2.5 rounded-xl text-sm font-bold shadow hover:opacity-90 disabled:opacity-50"
                style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
              >
                {applying ? 'Applying…' : 'Apply Template →'}
              </button>
            </div>
          )}

          {/* Upload mode */}
          {setupMode === 'upload' && (
            <div className="space-y-4">
              <input
                ref={fileInputRef}
                type="file"
                accept=".py,.rmd,.md,.ipynb"
                className="hidden"
                onChange={(e) => handleFiles(e.target.files)}
              />

              {uploadedFiles.length === 0 ? (
                <div
                  className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-all ${
                    dragOver ? 'border-violet-500 bg-violet-50' : 'border-violet-200 hover:border-violet-400 hover:bg-violet-50/50'
                  }`}
                  onClick={() => fileInputRef.current?.click()}
                  onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
                  onDragLeave={() => setDragOver(false)}
                  onDrop={(e) => { e.preventDefault(); setDragOver(false); handleFiles(e.dataTransfer.files) }}
                >
                  <div className="text-4xl mb-3">⬆️</div>
                  <div className="font-bold text-gray-700 mb-1">Drop your file here</div>
                  <div className="text-sm text-gray-400 mb-3">or click to browse</div>
                  <div className="flex justify-center gap-2 flex-wrap">
                    {['.py', '.rmd', '.md', '.ipynb'].map((ext) => (
                      <span key={ext} className="text-xs bg-violet-100 text-violet-700 px-2 py-0.5 rounded-full font-mono font-bold">
                        {ext}
                      </span>
                    ))}
                  </div>
                  <p className="text-xs text-gray-400 mt-3">We'll parse your file and convert it into interactive notebook lessons automatically.</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {uploadedFiles.map((f, i) => (
                    <div key={i} className="flex items-center gap-3 bg-gray-50 rounded-xl p-4 border border-gray-200">
                      <div className="text-2xl">
                        {f.name.endsWith('.py') ? '🐍' : f.name.endsWith('.rmd') ? '📊' : '📄'}
                      </div>
                      <div className="flex-1">
                        <div className="font-medium text-sm text-gray-800">{f.name}</div>
                        <div className="text-xs text-gray-400">{(f.size / 1024).toFixed(1)} KB</div>
                      </div>
                      <div className={`text-xs font-semibold px-2.5 py-1 rounded-full ${
                        f.status === 'done' ? 'bg-emerald-100 text-emerald-700'
                        : f.status === 'error' ? 'bg-red-100 text-red-700'
                        : 'bg-amber-100 text-amber-700'
                      }`}>
                        {f.status === 'processing' ? '⏳ Converting…'
                          : f.status === 'done' ? `✓ ${f.preview?.length ?? 0} sections found`
                          : '✗ Error'}
                      </div>
                      <button onClick={() => { setUploadedFiles([]); setUploadPreview(null) }}
                        className="text-gray-400 hover:text-gray-600 text-lg leading-none">×</button>
                    </div>
                  ))}

                  {uploadPreview && (
                    <div className="bg-violet-50 border border-violet-200 rounded-xl p-4 space-y-2">
                      <div className="font-semibold text-sm text-violet-800">Preview — {uploadPreview.sections.length} sections</div>
                      <div className="space-y-1 max-h-40 overflow-y-auto">
                        {uploadPreview.sections.map((s, i) => (
                          <div key={i} className="text-xs">
                            <span className="font-medium text-violet-700">{s.title}</span>
                            <span className="text-violet-500 ml-2">({s.lessons.length} lessons)</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {genMsg && <p className="text-red-600 text-sm">{genMsg}</p>}

                  <div className="flex gap-3">
                    <button
                      onClick={() => { setUploadedFiles([]); setUploadPreview(null) }}
                      className="border border-gray-300 text-gray-600 px-4 py-2 rounded-xl text-sm hover:bg-gray-50"
                    >
                      Change file
                    </button>
                    {uploadPreview && (
                      <button
                        onClick={handleApplyUpload}
                        disabled={applying}
                        className="text-white px-5 py-2 rounded-xl text-sm font-bold shadow hover:opacity-90 disabled:opacity-50"
                        style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
                      >
                        {applying ? 'Applying…' : 'Apply to Course →'}
                      </button>
                    )}
                  </div>
                </div>
              )}

              {uploading && (
                <div className="flex items-center gap-2 text-sm text-violet-600">
                  <div className="w-4 h-4 border-2 border-violet-600 border-t-transparent rounded-full animate-spin" />
                  Parsing your file into lessons…
                </div>
              )}
            </div>
          )}

          {/* AI mode */}
          {setupMode === 'ai' && (
            <div className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1.5">What will you teach?</label>
                  <input
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    placeholder="e.g. Introduction to Python for data scientists"
                    className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-violet-500 focus:outline-none"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-gray-700 mb-1.5">Level</label>
                    <select
                      value={level}
                      onChange={(e) => setLevel(e.target.value)}
                      className="w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none"
                    >
                      <option value="beginner">Beginner</option>
                      <option value="intermediate">Intermediate</option>
                      <option value="advanced">Advanced</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-gray-700 mb-1.5">Weeks</label>
                    <input
                      type="number" min={1} max={16} value={weeks}
                      onChange={(e) => setWeeks(Number(e.target.value))}
                      className="w-full border border-gray-200 rounded-xl px-3 py-2.5 text-sm focus:outline-none"
                    />
                  </div>
                </div>
              </div>

              <button
                onClick={handleGenerate}
                disabled={generating}
                className="text-white px-5 py-2.5 rounded-xl text-sm font-bold shadow hover:opacity-90 disabled:opacity-50 flex items-center gap-2"
                style={{ background: 'linear-gradient(90deg, #7C3AED, #06B6D4)' }}
              >
                {generating ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    Generating…
                  </>
                ) : '⚡ Preview AI Outline'}
              </button>

              {genMsg && <p className="text-red-600 text-sm">{genMsg}</p>}

              {generatedOutline && (
                <div className="bg-violet-50 border border-violet-200 rounded-xl p-5 space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="font-semibold text-violet-800 text-sm">
                      {outlineSource === 'ai' ? '🤖 AI Generated' : outlineSource === 'template' ? '📚 From Template' : '📋 Default Outline'}
                      {' '}— {generatedOutline.sections.length} weeks
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={handleGenerate}
                        className="text-xs border border-violet-300 text-violet-700 px-3 py-1.5 rounded-lg hover:bg-violet-100"
                      >
                        Regenerate
                      </button>
                      <button
                        onClick={handleApplyAI}
                        disabled={applying}
                        className="text-xs text-white px-3 py-1.5 rounded-lg font-bold disabled:opacity-50"
                        style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
                      >
                        {applying ? 'Applying…' : 'Apply to Course →'}
                      </button>
                    </div>
                  </div>
                  <div className="space-y-1.5 max-h-52 overflow-y-auto">
                    {generatedOutline.sections.map((sec, i) => (
                      <div key={i} className="text-xs">
                        <span className="font-semibold text-violet-700">{sec.title}</span>
                        <span className="text-violet-500 ml-2">— {sec.lessons?.length ?? 0} lessons</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Add section form */}
      {isProfessor && showAddSection && (
        <form
          onSubmit={handleAddSection}
          className="flex items-center gap-3 bg-white border border-gray-100 rounded-2xl px-5 py-4 shadow-sm"
        >
          <input
            value={newSectionTitle}
            onChange={(e) => setNewSectionTitle(e.target.value)}
            placeholder="Section title (e.g. Week 1: Getting Started)"
            className="flex-1 border border-gray-200 rounded-xl px-4 py-2 text-sm focus:ring-2 focus:ring-violet-500 focus:outline-none"
          />
          <button
            type="submit"
            disabled={addingSection || !newSectionTitle.trim()}
            className="text-white px-4 py-2 rounded-xl text-sm font-bold disabled:opacity-50"
            style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
          >
            {addingSection ? 'Adding…' : 'Add'}
          </button>
          <button
            type="button"
            onClick={() => setShowAddSection(false)}
            className="text-gray-400 hover:text-gray-600 text-sm"
          >
            Cancel
          </button>
        </form>
      )}

      {/* Empty state */}
      {sections.length === 0 && !showSetup && (
        <div className="bg-white border-2 border-dashed border-violet-200 rounded-2xl p-14 text-center">
          <div className="text-5xl mb-4">📖</div>
          <h3 className="font-bold text-gray-800 mb-2">No content yet</h3>
          <p className="text-gray-500 text-sm mb-6 max-w-sm mx-auto">
            {isProfessor
              ? 'Build your course content from templates, upload your existing files, or let AI generate an outline.'
              : 'Your professor is still setting up this course.'}
          </p>
          {isProfessor && (
            <button
              onClick={() => setShowSetup(true)}
              className="text-white px-6 py-3 rounded-xl font-bold shadow-lg hover:opacity-90 transition-all"
              style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
            >
              ✨ Set Up Course Content
            </button>
          )}
        </div>
      )}

      {/* Sections list */}
      {sections.length > 0 && (
        <div className="space-y-4">
          {sections.map((section) => (
            <div key={section.id} className="bg-white border border-gray-100 rounded-2xl overflow-hidden shadow-sm">
              {/* Section header */}
              <div
                className="flex items-center justify-between px-5 py-4"
                style={{ background: 'linear-gradient(90deg, #F5F3FF, #EEF2FF)' }}
              >
                <div>
                  <h3 className="font-bold text-gray-800">{section.title}</h3>
                  {section.description && <p className="text-xs text-gray-500 mt-0.5">{section.description}</p>}
                </div>
                {isProfessor && (
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => setAddingLessonToSection(section.id)}
                      className="text-xs border border-violet-300 text-violet-700 px-3 py-1.5 rounded-lg hover:bg-violet-50 font-semibold"
                    >
                      + Lesson
                    </button>
                    <button
                      onClick={() => handleDeleteSection(section.id)}
                      className="text-xs text-red-400 hover:text-red-600 px-2 py-1"
                    >
                      ✕
                    </button>
                  </div>
                )}
              </div>

              {/* Lessons */}
              <div className="divide-y divide-gray-50">
                {section.lessons.length === 0 && (
                  <div className="px-5 py-4 text-xs text-gray-400">No lessons yet.</div>
                )}
                {section.lessons.map((lesson, li) => (
                  <div key={lesson.id} className="flex items-center gap-3 px-5 py-3.5 hover:bg-violet-50/30 transition-colors">
                    <div className="w-7 h-7 rounded-lg bg-violet-100 flex items-center justify-center text-xs font-bold text-violet-600 flex-shrink-0">
                      {li + 1}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-semibold text-gray-800 truncate">{lesson.title}</div>
                      {lesson.description && <div className="text-xs text-gray-400 truncate">{lesson.description}</div>}
                    </div>
                    <div className="text-xs text-gray-400 flex-shrink-0">{lesson.estimated_minutes}m</div>
                    <div className="text-xs text-gray-400 flex-shrink-0">{lesson.block_count} blocks</div>
                    {isProfessor ? (
                      <div className="flex items-center gap-2 flex-shrink-0">
                        <Link
                          to={`/lessons/${lesson.id}/edit`}
                          className="text-xs border border-violet-300 text-violet-700 rounded-lg px-3 py-1.5 hover:bg-violet-50 font-semibold"
                        >
                          Edit
                        </Link>
                        <button onClick={() => handleDeleteLesson(lesson.id)}
                          className="text-xs text-red-400 hover:text-red-600">✕</button>
                      </div>
                    ) : (
                      <Link
                        to={`/lessons/${lesson.id}`}
                        className="text-xs text-white rounded-xl px-4 py-1.5 font-bold flex-shrink-0 hover:opacity-90"
                        style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
                      >
                        Open →
                      </Link>
                    )}
                  </div>
                ))}

                {/* Add lesson inline */}
                {isProfessor && addingLessonToSection === section.id && (
                  <div className="px-5 py-3 flex items-center gap-3">
                    <input
                      value={newLessonTitle}
                      onChange={(e) => setNewLessonTitle(e.target.value)}
                      placeholder="Lesson title…"
                      autoFocus
                      className="flex-1 border border-gray-200 rounded-xl px-3 py-2 text-sm focus:ring-2 focus:ring-violet-500 focus:outline-none"
                      onKeyDown={(e) => e.key === 'Enter' && handleAddLesson(section.id)}
                    />
                    <button
                      onClick={() => handleAddLesson(section.id)}
                      className="text-xs text-white rounded-lg px-3 py-2 font-bold"
                      style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
                    >
                      Add
                    </button>
                    <button
                      onClick={() => { setAddingLessonToSection(null); setNewLessonTitle('') }}
                      className="text-xs text-gray-400 hover:text-gray-600"
                    >
                      Cancel
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
