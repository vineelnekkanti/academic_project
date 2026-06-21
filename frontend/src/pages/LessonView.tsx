import { useEffect, useRef, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { contentApi, aiTutorApi } from '@/services/api'
import type { LessonFull, ContentBlock } from '@/types'

type BlockOutput = { output?: string; error?: string; execution_time_ms?: number }

// ── Markdown renderer ─────────────────────────────────────────────────────────

function MarkdownBlock({ content }: { content: string }) {
  const html = content
    .replace(/^### (.+)$/gm, '<h3 class="text-base font-bold mt-4 mb-1 text-gray-800">$1</h3>')
    .replace(/^## (.+)$/gm, '<h2 class="text-lg font-bold mt-5 mb-2 text-gray-800">$1</h2>')
    .replace(/^# (.+)$/gm, '<h1 class="text-xl font-bold mt-6 mb-2 text-gray-900">$1</h1>')
    .replace(/\*\*(.+?)\*\*/g, '<strong class="font-semibold">$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/`([^`\n]+)`/g, '<code class="bg-violet-50 text-violet-700 px-1.5 py-0.5 rounded text-sm font-mono border border-violet-100">$1</code>')
    .replace(/```[\w]*\n([\s\S]*?)```/g, '<pre class="bg-gray-900 text-green-300 rounded-xl p-4 text-sm font-mono overflow-x-auto my-3 whitespace-pre-wrap">$1</pre>')
    .replace(/^- (.+)$/gm, '<li class="ml-5 list-disc text-sm text-gray-700">$1</li>')
    .replace(/^\d+\. (.+)$/gm, '<li class="ml-5 list-decimal text-sm text-gray-700">$1</li>')
    .replace(/\n\n/g, '</p><p class="mb-3 text-gray-700 leading-relaxed text-sm">')
  return (
    <div
      className="prose-sm max-w-none leading-relaxed"
      dangerouslySetInnerHTML={{ __html: `<p class="mb-3 text-gray-700 leading-relaxed text-sm">${html}</p>` }}
    />
  )
}

// ── Runnable code cell ────────────────────────────────────────────────────────

function CodeCell({ block }: { block: ContentBlock }) {
  const [code, setCode] = useState(block.content)
  const [output, setOutput] = useState<BlockOutput | null>(null)
  const [running, setRunning] = useState(false)
  const rows = Math.max(3, code.split('\n').length)

  const run = async () => {
    setRunning(true)
    try {
      const res = await contentApi.runBlock(block.id, code, block.language)
      setOutput(res.data)
    } catch {
      setOutput({ error: 'Sandbox unavailable. Make sure sandbox runners are active.' })
    } finally {
      setRunning(false)
    }
  }

  return (
    <div className="rounded-2xl overflow-hidden border border-gray-200 my-4 shadow-sm">
      {/* Cell header */}
      <div className="flex items-center justify-between px-4 py-2 bg-gray-900 border-b border-gray-700">
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-red-500 opacity-60" />
          <div className="w-2.5 h-2.5 rounded-full bg-yellow-500 opacity-60" />
          <div className="w-2.5 h-2.5 rounded-full bg-green-500 opacity-60" />
          <span className="text-xs text-gray-500 ml-2 font-mono">{block.language}</span>
        </div>
        <button
          onClick={run}
          disabled={running}
          className="flex items-center gap-1.5 text-xs font-bold text-white px-3 py-1 rounded-full disabled:opacity-50 transition-all"
          style={{ background: 'linear-gradient(90deg, #7C3AED, #06B6D4)' }}
        >
          {running ? (
            <>
              <svg className="animate-spin h-3 w-3" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
              </svg>
              Running…
            </>
          ) : (
            <>▶ Run</>
          )}
        </button>
      </div>
      {/* Editor */}
      <textarea
        value={code}
        onChange={(e) => setCode(e.target.value)}
        spellCheck={false}
        rows={rows}
        className="w-full bg-gray-900 text-emerald-300 font-mono text-sm p-4 focus:outline-none resize-none"
        style={{ fontFamily: "'Fira Code', 'Cascadia Code', 'Consolas', monospace" }}
      />
      {/* Output */}
      {output && (
        <div className="bg-black px-4 py-3 border-t border-gray-800">
          {output.output && (
            <pre className="text-emerald-400 text-xs font-mono whitespace-pre-wrap">{output.output}</pre>
          )}
          {output.error && (
            <pre className="text-red-400 text-xs font-mono whitespace-pre-wrap">{output.error}</pre>
          )}
          {!output.output && !output.error && (
            <span className="text-gray-600 text-xs">(no output)</span>
          )}
          {output.execution_time_ms !== undefined && (
            <div className="text-gray-700 text-xs mt-1.5">{output.execution_time_ms}ms</div>
          )}
        </div>
      )}
    </div>
  )
}

// ── AI Buddy ──────────────────────────────────────────────────────────────────

type ChatMessage = { role: 'ai' | 'user'; text: string }

const SOCRATIC_RESPONSES = [
  "Great question! Before I answer, what do you think happens when you run that?",
  "Let me give you a hint: look at the data type of the variable. What type is it?",
  "You're close! Try adding a print() statement to see what the value is at each step.",
  "Think about it this way: what does the function need to return? Work backwards from the expected output.",
  "That's a common confusion! In Python, remember that variables inside a function don't affect variables outside. Can you spot where that might be causing your issue?",
  "Good instinct! Try running just that one code cell and check the output carefully.",
  "Hint: pay attention to indentation — Python is very strict about it. Count the spaces!",
  "You're on the right track. What does `type(x)` return? That might give you a clue.",
]

function AiBuddy({ lessonTitle, language }: { lessonTitle: string; language: string }) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'ai',
      text: `Hi! I'm your AI Buddy for "${lessonTitle}". Ask me anything about the lesson, your code, or errors you're seeing. I'll help you figure it out! 🎯`,
    },
  ])
  const [input, setInput] = useState('')
  const [thinking, setThinking] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const send = async () => {
    if (!input.trim()) return
    const userMsg = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', text: userMsg }])
    setThinking(true)

    try {
      const res = await aiTutorApi.lessonChat({ lesson_title: lessonTitle, user_message: userMsg, language })
      setMessages((prev) => [...prev, { role: 'ai', text: res.data.response }])
    } catch {
      const fallback = SOCRATIC_RESPONSES[Math.floor(Math.random() * SOCRATIC_RESPONSES.length)]
      setMessages((prev) => [...prev, { role: 'ai', text: fallback }])
    } finally {
      setThinking(false)
    }
  }

  const quickPrompts = ['Explain this concept', 'I got an error', 'Give me a hint', 'What does this do?']

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div
        className="px-4 py-3 flex items-center gap-2 flex-shrink-0"
        style={{ background: 'linear-gradient(90deg, #7C3AED, #06B6D4)' }}
      >
        <div className="w-2 h-2 rounded-full bg-yellow-300 animate-pulse" />
        <span className="text-white font-bold text-sm">AI Buddy</span>
        <span className="text-white/60 text-xs ml-auto">Socratic tutor</span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-3 space-y-3 bg-white">
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {m.role === 'ai' && (
              <div className="w-6 h-6 rounded-full bg-violet-100 flex items-center justify-center text-xs mr-2 flex-shrink-0 mt-0.5">
                🤖
              </div>
            )}
            <div
              className={`max-w-[85%] px-3 py-2.5 rounded-2xl text-xs leading-relaxed ${
                m.role === 'user'
                  ? 'text-white rounded-tr-sm'
                  : 'bg-violet-50 text-gray-800 border border-violet-100 rounded-tl-sm'
              }`}
              style={m.role === 'user' ? { background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' } : {}}
            >
              {m.text}
            </div>
          </div>
        ))}

        {thinking && (
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-full bg-violet-100 flex items-center justify-center text-xs">🤖</div>
            <div className="bg-violet-50 border border-violet-100 rounded-2xl rounded-tl-sm px-3 py-2.5 flex items-center gap-1">
              <div className="w-1.5 h-1.5 rounded-full bg-violet-400 typing-dot" />
              <div className="w-1.5 h-1.5 rounded-full bg-violet-400 typing-dot" />
              <div className="w-1.5 h-1.5 rounded-full bg-violet-400 typing-dot" />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick prompts */}
      <div className="px-3 py-2 border-t border-gray-100 bg-gray-50 flex flex-wrap gap-1.5">
        {quickPrompts.map((p) => (
          <button
            key={p}
            onClick={() => { setInput(p); }}
            className="text-xs bg-white border border-violet-200 text-violet-600 px-2.5 py-1 rounded-full hover:bg-violet-50 transition-all"
          >
            {p}
          </button>
        ))}
      </div>

      {/* Input */}
      <div className="flex items-center gap-2 px-3 py-3 border-t border-gray-100 bg-white flex-shrink-0">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && send()}
          placeholder="Ask anything…"
          className="flex-1 border border-gray-200 rounded-xl px-3 py-2 text-xs focus:ring-2 focus:ring-violet-500 focus:outline-none"
        />
        <button
          onClick={send}
          disabled={!input.trim() || thinking}
          className="w-8 h-8 rounded-full flex items-center justify-center text-white disabled:opacity-40 flex-shrink-0"
          style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
        >
          →
        </button>
      </div>
    </div>
  )
}

// ── Main LessonView ───────────────────────────────────────────────────────────

export default function LessonView() {
  const { lessonId } = useParams<{ lessonId: string }>()
  const [lesson, setLesson] = useState<LessonFull | null>(null)
  const [completing, setCompleting] = useState(false)
  const [completed, setCompleted] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [buddyOpen, setBuddyOpen] = useState(true)

  useEffect(() => {
    if (!lessonId) return
    contentApi.getLesson(lessonId)
      .then((r) => {
        setLesson(r.data)
        setCompleted(r.data.progress?.completed ?? false)
      })
      .catch(() => setError('Could not load lesson.'))
  }, [lessonId])

  const handleComplete = async () => {
    if (!lessonId || completed) return
    setCompleting(true)
    try {
      await contentApi.completeLesson(lessonId)
      setCompleted(true)
    } finally {
      setCompleting(false)
    }
  }

  if (error) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="text-center">
          <div className="text-5xl mb-4">😕</div>
          <p className="text-red-600 font-medium">{error}</p>
          <Link to="/courses" className="text-violet-600 text-sm mt-3 inline-block hover:underline">← Back to courses</Link>
        </div>
      </div>
    )
  }

  if (!lesson) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="w-8 h-8 border-2 border-violet-600 border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  const language = lesson.blocks.find((b) => b.block_type === 'code')?.language ?? 'python'

  return (
    <div className="flex gap-0 -mx-6 -mt-6 min-h-[calc(100vh-4rem)]">
      {/* Main notebook */}
      <div className="flex-1 overflow-y-auto">
        {/* Top bar */}
        <div className="sticky top-0 z-10 bg-white/95 backdrop-blur border-b border-gray-100 px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link to="/courses" className="text-xs text-gray-400 hover:text-violet-600 transition-colors">
              ← Courses
            </Link>
            <span className="text-gray-200">|</span>
            <div>
              <span className="text-xs text-gray-500">{lesson.estimated_minutes} min · </span>
              <span className="text-xs text-gray-500">Your session</span>
            </div>
          </div>
          <div className="flex items-center gap-3">
            {!buddyOpen && (
              <button
                onClick={() => setBuddyOpen(true)}
                className="text-xs border border-violet-300 text-violet-700 px-3 py-1.5 rounded-full hover:bg-violet-50"
              >
                🤖 AI Buddy
              </button>
            )}
            {completed ? (
              <span className="bg-emerald-100 text-emerald-700 text-xs px-3 py-1.5 rounded-full font-semibold flex items-center gap-1">
                ✓ Completed
              </span>
            ) : (
              <button
                onClick={handleComplete}
                disabled={completing}
                className="text-white text-xs px-4 py-2 rounded-xl font-bold shadow hover:opacity-90 disabled:opacity-60"
                style={{ background: 'linear-gradient(90deg, #10B981, #059669)' }}
              >
                {completing ? 'Saving…' : '✓ Mark Complete'}
              </button>
            )}
          </div>
        </div>

        {/* Lesson content */}
        <div className="px-8 py-6 max-w-3xl">
          <h1 className="text-2xl font-bold text-gray-900 mb-1">{lesson.title}</h1>
          {lesson.description && <p className="text-gray-500 text-sm mb-6">{lesson.description}</p>}

          <div className="space-y-1">
            {lesson.blocks.length === 0 && (
              <div className="text-center py-16 text-gray-400 border-2 border-dashed border-gray-200 rounded-2xl">
                No content yet.
              </div>
            )}
            {lesson.blocks.map((block) => {
              if (block.block_type === 'heading') {
                return (
                  <h2 key={block.id} className="text-xl font-bold text-gray-900 mt-8 mb-3 border-b border-gray-100 pb-2">
                    {block.content}
                  </h2>
                )
              }
              if (block.block_type === 'markdown') {
                return (
                  <div key={block.id} className="py-1">
                    <MarkdownBlock content={block.content} />
                  </div>
                )
              }
              if (block.block_type === 'code') {
                return <CodeCell key={block.id} block={block} />
              }
              return null
            })}
          </div>

          {/* Footer */}
          {lesson.blocks.length > 0 && (
            <div className="mt-10 pt-6 border-t border-gray-100 flex items-center justify-between">
              <Link to="/courses" className="text-sm text-gray-400 hover:text-violet-600 transition-colors">
                ← Back to course
              </Link>
              {!completed ? (
                <button
                  onClick={handleComplete}
                  disabled={completing}
                  className="text-white px-6 py-2.5 rounded-xl font-bold shadow hover:opacity-90 disabled:opacity-60"
                  style={{ background: 'linear-gradient(90deg, #10B981, #059669)' }}
                >
                  {completing ? 'Saving…' : '✓ Mark Lesson Complete'}
                </button>
              ) : (
                <span className="text-emerald-600 font-semibold text-sm">
                  ✓ You completed this lesson!
                </span>
              )}
            </div>
          )}
        </div>
      </div>

      {/* AI Buddy sidebar */}
      {buddyOpen && (
        <div
          className="w-72 flex-shrink-0 border-l border-gray-100 flex flex-col"
          style={{ height: 'calc(100vh - 4rem)', position: 'sticky', top: '4rem' }}
        >
          <div className="flex-shrink-0 flex items-center justify-end px-2 py-1 bg-white border-b border-gray-100">
            <button
              onClick={() => setBuddyOpen(false)}
              className="text-gray-400 hover:text-gray-600 text-sm px-2 py-1"
              title="Hide AI Buddy"
            >
              ×
            </button>
          </div>
          <div className="flex-1 overflow-hidden">
            <AiBuddy lessonTitle={lesson.title} language={language} />
          </div>
        </div>
      )}
    </div>
  )
}
