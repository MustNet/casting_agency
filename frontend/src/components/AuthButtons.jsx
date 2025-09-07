// frontend/src/components/AuthButtons.jsx
import React from 'react'
import { useAuth0 } from '@auth0/auth0-react'

export default function AuthButtons() {
  const { loginWithRedirect, logout, isAuthenticated, user } = useAuth0()

  return (
    <div style={{ marginBottom: 16 }}>
      {isAuthenticated ? (
        <>
          <div style={{ marginBottom: 8 }}>
            Welcome, <strong>{user?.name || user?.email || 'user'}</strong>
          </div>
          <button
            onClick={() =>
              logout({ logoutParams: { returnTo: window.location.origin } })
            }
            style={{ marginRight: 8 }}
          >
            Logout
          </button>
        </>
      ) : (
        <button onClick={() => loginWithRedirect()}>
          Login
        </button>
      )}
    </div>
  )
}
