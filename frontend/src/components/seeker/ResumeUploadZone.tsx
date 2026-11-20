import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, AlertCircle } from 'lucide-react'
import { cn } from '@/lib/utils'

interface Props {
  onFile:   (file: File) => void
  disabled?: boolean
}

export function ResumeUploadZone({ onFile, disabled }: Props) {
  const [dragError, setDragError] = useState('')

  const onDrop = useCallback((accepted: File[], rejected: { file: File; errors: { code: string }[] }[]) => {
    setDragError('')

    if (rejected.length > 0) {
      const err = rejected[0].errors[0]
      if (err.code === 'file-too-large') {
        setDragError('File is too large. Maximum size is 5MB.')
      } else if (err.code === 'file-invalid-type') {
        setDragError('Only PDF files are accepted.')
      } else {
        setDragError('Invalid file. Please upload a PDF resume.')
      }
      return
    }

    if (accepted.length > 0) {
      onFile(accepted[0])
    }
  }, [onFile])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept:   { 'application/pdf': ['.pdf'] },
    maxSize:  5 * 1024 * 1024,
    multiple: false,
    disabled,
  })

  return (
    <div className="w-full">
      <div
        {...getRootProps()}
        className={cn(
          'group flex cursor-pointer flex-col items-center justify-center gap-3',
          'rounded-xl border-2 border-dashed p-8 text-center transition-all',
          isDragActive
            ? 'border-primary bg-primary/5 scale-[1.02]'
            : 'border-border bg-muted/30 hover:border-primary/50 hover:bg-primary/5',
          disabled && 'cursor-not-allowed opacity-60',
        )}
      >
        <input {...getInputProps()} />

        <div className={cn(
          'flex h-14 w-14 items-center justify-center rounded-2xl transition-colors',
          isDragActive ? 'bg-primary/10 text-primary' : 'bg-muted text-muted-foreground group-hover:bg-primary/10 group-hover:text-primary',
        )}>
          {isDragActive ? (
            <FileText className="h-7 w-7" />
          ) : (
            <Upload className="h-7 w-7" />
          )}
        </div>

        <div>
          <p className="font-semibold text-sm">
            {isDragActive ? 'Drop your resume here' : 'Upload Your Resume'}
          </p>
          <p className="text-xs text-muted-foreground mt-1">
            Drag & drop your PDF or{' '}
            <span className="text-primary font-medium">click to browse</span>
          </p>
          <p className="text-xs text-muted-foreground mt-1">PDF only • Max 5MB</p>
        </div>
      </div>

      {dragError && (
        <div className="mt-2 flex items-center gap-1.5 text-xs text-destructive">
          <AlertCircle className="h-3.5 w-3.5" />
          {dragError}
        </div>
      )}
    </div>
  )
}