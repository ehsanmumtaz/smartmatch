import { useEffect, useRef } from 'react'

interface UsePollingOptions {
  enabled:  boolean
  interval: number
  onPoll:   () => Promise<void>
}

/**
 * Polls a function at a given interval while enabled.
 * Stops automatically when enabled becomes false.
 * Used for checking resume processing status.
 */
export function usePolling({ enabled, interval, onPoll }: UsePollingOptions) {
  const onPollRef = useRef(onPoll)
  onPollRef.current = onPoll

  useEffect(() => {
    if (!enabled) return

    const id = setInterval(() => {
      onPollRef.current()
    }, interval)

    return () => clearInterval(id)
  }, [enabled, interval])
}