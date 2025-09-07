// src/hooks/usePermissions.js
import { useEffect, useState } from 'react'

/**
 * Minimaler JWT-Decoder (nur Payload). Keine externe Abhängigkeit.
 * returns object or null
 */
function decodeJwt(token) {
  if (!token) return null
  try {
    const parts = token.split('.')
    if (parts.length < 2) return null
    let payload = parts[1]
    // base64url -> base64
    payload = payload.replace(/-/g, '+').replace(/_/g, '/')
    // pad
    switch (payload.length % 4) {
      case 2: payload += '=='; break
      case 3: payload += '='; break
      default: break
    }
    const decoded = atob(payload) // browser built-in
    // percent-encoding trick to get proper utf8
    const json = decodeURIComponent(decoded.split('').map((c) => {
      return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2)
    }).join(''))
    return JSON.parse(json)
  } catch (e) {
    console.error('decodeJwt error', e)
    return null
  }
}

/**
 * Hook, der das Access Token per getAccessTokenSilently holt und permissions extrahiert.
 */
export default function usePermissions(getAccessTokenSilently) {
  const [permissions, setPermissions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let cancelled = false
    const load = async () => {
      try {
        setLoading(true)
        const token = await getAccessTokenSilently().catch(() => null)
        if (!token) {
          if (!cancelled) setPermissions([])
          return
        }
        const payload = decodeJwt(token)
        const perms = (payload && payload.permissions) ? payload.permissions : []
        if (!cancelled) setPermissions(perms)
      } catch (err) {
        if (!cancelled) {
          setError(err)
          setPermissions([])
        }
      } finally {
        if (!cancelled) setLoading(false)
      }
    }
    load()
    return () => { cancelled = true }
  }, [getAccessTokenSilently])

  const hasPermission = (perm) => permissions.includes(perm)

  return { permissions, loading, error, hasPermission }
}
