import { useEffect, useState, useCallback } from 'react'
import { useParams, Link } from 'react-router-dom'
import { contentApi } from '@/services/api'
import type { LessonFull, ContentBlock } from '@/types'

type LocalBlock = Omit<ContentBlock, 'id' | 'lesson_id' | 'order_index'> & { id: string; _isNew?: boolean }
type BlockOutput = { output?: string; error?: string; execution_time_ms?: number }

function BlockEditorCard({
  block, index, total, outputs,
  onChange, onDelete, onMoveUp, onMoveDown, onRun,
  running,
}: {
  block: LocalBlock
  index: number
  total: number
  outputs: Record<string, BlockOutput>
  onChange: (id: string, patch: Partial<LocalBlock>) => void
  onDelete: (id: string) => void
  onMoveUp: (id: string) => void
  onMoveDown: (id: string) => void
  onRun: (block: LocalBlock) => void
  running: string | null
}) {
  const output = outputs[block.id]

  return (
    <div className="group border rounded-xl overflow-hidden bg-white shadow-sm hover:shadow-md transition-shadow">
      {/* Block toolbar */}
      <div className="flex items-center gap-2 px-3 py-1.5 bg-gray-50 border-b text-xs">
        <select
          value={block.block_type}
          onChange={(e) => onChange(block.id, { block_type: e.target.value as LocalBlock['block_type'] })}
          className="border rounded px-2 py-0.5 text-xs bg-white focus:outline-none"
        >
          <option value="markdown">Markdown</option>
          <option value="code">Code</option>
          <option value="heading">Heading</option>
        </select>
        {block.block_type === 'code' && (
          <select
            value={block.language}
            onChange={(e) => onChange(block.id, { language: e.target.value })}
            className="border rounded px-2 py-0.5 text-xs bg-white focus:outline-none"
          >
            <option value="python">Python</option>
            <option value="r">R</option>
          </select>
        )}
        <span className="text-gray-400 ml-auto flex items-center gap-1">
          <button onClick={() => onMoveUp(block.id)} disabled={index === 0}
            className="px-1.5 py-0.5 rounded hover:bg-gray-200 disabled:opacity-30" title="Move up">↑</button>
          <button onClick={() => onMoveDown(block.id)} disabled={index === total - 1}
            className="px-1.5 py-0.5 rounded hover:bg-gray-200 disabled:opacity-30" title="Move down">↓</button>
          <button onClick={() => onDelete(block.id)}
            className="px-1.5 py-0.5 rounded hover:bg-red-100 text-red-500" title="Delete">✕</button>
        </span>
      </div>

      {/* Block content */}
      {block.block_type === 'heading' && (
        <input
          value={block.content}
          onChange={(e) => onChange(block.id, { content: e.target.value })}
          placeholder="Section heading…"
          className="w-full px-4 py-3 text-xl font-bold focus:outline-none border-none"
        />
      )}
      {block.block_type === 'markdown' && (
        <textarea
          value={block.content}
          onChange={(e) => onChange(block.id, { content: e.target.value })}
          placeholder="Write markdown here…&#10;&#10;## Headers&#10;**bold**, *italic*, `code`&#10;- list items"
          rows={Math.max(4, (block.content.match(/\n/g) || []).length + 2)}
          spellCheck={false}
          className="w-full px-4 py-3 font-mono text-sm focus:outline-none resize-none border-none text-gray-700"
        />
      )}
      {block.block_type === 'code' && (
        <>
          <div className="relative">
            <textarea
              value={block.content}
              onChange={(e) => onChange(block.id, { content: e.target.value })}
              placeholder="# Write your code here…"
              rows={Math.max(4, (block.content.match(/\n/g) || []).length + 2)}
              spellCheck={false}
              className="w-full bg-gray-900 text-green-300 font-mono text-sm px-4 py-3 focus:outline-none resize-none border-none"
            />
            <button
              onClick={() => onRun(block)}
              disabled={running === block.id}
              className="absolute bottom-2 right-2 text-xs bg-green-600 hover:bg-green-700 text-white px-3 py-1 rounded disabled:opacity-50 flex items-center gap-1"
            >
              {running === block.id ? (
                <><svg className="animate-spin h-3 w-3" viewBox="0 0 24 24" fill="none"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"/></svg> Running</>
              ) : '▶ Run'}
            </button>
          </div>
          {output && (
            <div className="bg-black px-4 py-3 border-t border-gray-700">
              {output.output && <pre className="text-green-400 text-xs font-mono whitespace-pre-wrap">{output.output}</pre>}
              {output.error && <pre className="text-red-400 text-xs font-mono whitespace-pre-wrap">{output.error}</pre>}
              {!output.output && !output.error && <span className="text-gray-500 text-xs">(no output)</span>}
            </div>
          )}
        </>
      )}
    </div>
  )
}

export default function LessonEditor() {
  const { lessonId } = useParams<{ lessonId: string }>()
  const [lesson, setLesson] = useState<LessonFull | null>(null)
  const [blocks, setBlocks] = useState<LocalBlock[]>([])
  const [outputs, setOutputs] = useState<Record<string, BlockOutput>>({})
  const [running, setRunning] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!lessonId) return
    contentApi.getLesson(lessonId)
      .then((r) => {
        setLesson(r.data)
        setBlocks(r.data.blocks.map((b) => ({ ...b })))
      })
      .catch(() => setError('Could not load lesson.'))
  }, [lessonId])

  const onChange = useCallback((id: string, patch: Partial<LocalBlock>) => {
    setBlocks((prev) => prev.map((b) => (b.id === id ? { ...b, ...patch } : b)))
    setSaved(false)
  }, [])

  const onDelete = useCallback((id: string) => {
    setBlocks((prev) => prev.filter((b) => b.id !== id))
    setSaved(false)
  }, [])

  const onMoveUp = useCallback((id: string) => {
    setBlocks((prev) => {
      const i = prev.findIndex((b) => b.id === id)
      if (i <= 0) return prev
      const arr = [...prev]
      ;[arr[i - 1], arr[i]] = [arr[i], arr[i - 1]]
      return arr
    })
    setSaved(false)
  }, [])

  const onMoveDown = useCallback((id: string) => {
    setBlocks((prev) => {
      const i = prev.findIndex((b) => b.id === id)
      if (i >= prev.length - 1) return prev
      const arr = [...prev]
      ;[arr[i], arr[i + 1]] = [arr[i + 1], arr[i]]
      return arr
    })
    setSaved(false)
  }, [])

  const addBlock = (type: 'markdown' | 'code' | 'heading') => {
    const id = `new-${Date.now()}`
    setBlocks((prev) => [...prev, {
      id, lesson_id: lessonId ?? '', block_type: type,
      content: type === 'code' ? '# Add your code here\nprint("Hello!")' : '',
      language: 'python', order_index: prev.length, _isNew: true,
    }])
    setSaved(false)
  }

  const onRun = async (block: LocalBlock) => {
    setRunning(block.id)
    try {
      const res = await contentApi.runBlock(block.id, block.content, block.language)
      setOutputs((prev) => ({ ...prev, [block.id]: res.data }))
    } catch {
      setOutputs((prev) => ({ ...prev, [block.id]: { error: 'Sandbox unavailable.' } }))
    } finally {
      setRunning(null)
    }
  }

  const save = async () => {
    if (!lessonId) return
    setSaving(true)
    setError(null)
    try {
      await contentApi.saveBlocks(lessonId, blocks.map((b, i) => ({
        block_type: b.block_type,
        content: b.content,
        language: b.language,
        order_index: i,
      })))
      // Reload to get server-assigned IDs for new blocks
      const res = await contentApi.getLesson(lessonId)
      setBlocks(res.data.blocks.map((b) => ({ ...b })))
      setSaved(true)
    } catch {
      setError('Save failed. Check your connection.')
    } finally {
      setSaving(false)
    }
  }

  if (error) return <div className="text-red-600 p-8">{error}</div>
  if (!lesson) return <div className="text-gray-400 p-8 text-center">Loading editor…</div>

  return (
    <div className="max-w-3xl mx-auto space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs text-gray-400 mb-1">
            <Link to="/courses" className="hover:underline">Courses</Link> / Lesson Editor
          </div>
          <h1 className="text-xl font-bold">{lesson.title}</h1>
          {lesson.description && <p className="text-gray-500 text-sm">{lesson.description}</p>}
        </div>
        <div className="flex items-center gap-2">
          {saved && <span className="text-green-600 text-sm">✓ Saved</span>}
          <button
            onClick={save}
            disabled={saving}
            className="bg-blue-700 text-white px-4 py-2 rounded-lg text-sm hover:bg-blue-800 disabled:opacity-60 font-medium"
          >
            {saving ? 'Saving…' : 'Save'}
          </button>
        </div>
      </div>

      {/* Blocks */}
      <div className="space-y-3">
        {blocks.length === 0 && (
          <div className="text-center py-12 text-gray-400 border border-dashed rounded-xl">
            No blocks yet. Add one below.
          </div>
        )}
        {blocks.map((block, i) => (
          <BlockEditorCard
            key={block.id}
            block={block}
            index={i}
            total={blocks.length}
            outputs={outputs}
            onChange={onChange}
            onDelete={onDelete}
            onMoveUp={onMoveUp}
            onMoveDown={onMoveDown}
            onRun={onRun}
            running={running}
          />
        ))}
      </div>

      {/* Add block toolbar */}
      <div className="flex items-center gap-2 py-2">
        <span className="text-xs text-gray-500 font-medium">Add block:</span>
        <button onClick={() => addBlock('markdown')}
          className="text-xs border border-gray-300 px-3 py-1.5 rounded-lg hover:bg-gray-50 flex items-center gap-1">
          <span>📝</span> Text
        </button>
        <button onClick={() => addBlock('code')}
          className="text-xs border border-gray-300 px-3 py-1.5 rounded-lg hover:bg-gray-50 flex items-center gap-1">
          <span>💻</span> Code
        </button>
        <button onClick={() => addBlock('heading')}
          className="text-xs border border-gray-300 px-3 py-1.5 rounded-lg hover:bg-gray-50 flex items-center gap-1">
          <span>H</span> Heading
        </button>
      </div>

      {error && <div className="text-red-600 bg-red-50 border border-red-200 p-3 rounded text-sm">{error}</div>}
    </div>
  )
}
