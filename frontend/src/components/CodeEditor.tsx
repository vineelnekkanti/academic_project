import Editor from '@monaco-editor/react'

interface CodeEditorProps {
  language?: string
  value: string
  onChange: (val: string) => void
  readOnly?: boolean
  height?: string
}

export default function CodeEditor({
  language = 'python',
  value,
  onChange,
  readOnly = false,
  height = '400px',
}: CodeEditorProps) {
  return (
    <div className="border rounded overflow-hidden" style={{ height }}>
      <Editor
        height={height}
        language={language}
        value={value}
        onChange={(v) => onChange(v ?? '')}
        options={{
          readOnly,
          minimap: { enabled: false },
          fontSize: 14,
          scrollBeyondLastLine: false,
          tabSize: 4,
          insertSpaces: true,
        }}
        theme="vs-dark"
      />
    </div>
  )
}
