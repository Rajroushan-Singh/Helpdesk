import { useCallback, useEffect, useRef, useState } from 'react'
import { errorMessage } from '../services/tickets'

export default function useApi(request) {
  const [state, setState] = useState({ data: null, error: '', loading: true })
  const latest = useRef(0)
  const reload = useCallback(async () => {
    const id = ++latest.current
    setState((s) => ({ ...s, loading: true, error: '' }))
    try {
      const data = await request()
      if (id === latest.current) setState({ data, error: '', loading: false })
    } catch (e) {
      if (id === latest.current) setState((s) => ({ ...s, error: errorMessage(e), loading: false }))
    }
  }, [request])
  useEffect(() => { reload() }, [reload])
  return { ...state, reload }
}
