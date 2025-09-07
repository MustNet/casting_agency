// frontend/src/main.jsx  (debug safe version)
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import { Auth0Provider } from '@auth0/auth0-react'
import './index.css'

const domain = import.meta.env.VITE_AUTH0_DOMAIN
const clientId = import.meta.env.VITE_AUTH0_CLIENT_ID
const audience = import.meta.env.VITE_AUTH0_AUDIENCE

// Loggt die envs sichtbar in der Browser-Konsole
console.log('VITE envs:', { domain, clientId, audience })

const root = ReactDOM.createRoot(document.getElementById('root'))

if (!domain || !clientId || !audience) {
  // show a clear message in the page so we don't get a white screen
  root.render(
    <div style={{ padding: 24, fontFamily: 'sans-serif' }}>
      <h2 style={{ color: 'crimson' }}>Missing Vite env variables</h2>
      <p>Please create <code>frontend/.env</code> with the following keys (no quotes):</p>
      <pre>
{`VITE_AUTH0_DOMAIN=dev-nz2uujp47cdujste.us.auth0.com
VITE_AUTH0_CLIENT_ID=OIpldwhi562fL8rDTnLdDnJ1S4sNmqRj
VITE_AUTH0_AUDIENCE=https://casting-agency/api
VITE_API_BASE=http://127.0.0.1:5000`}
      </pre>
      <p>Current values:</p>
      <pre>{JSON.stringify({ domain, clientId, audience }, null, 2)}</pre>
      <p>After editing the file, stop the dev server and run <code>npm run dev</code> again.</p>
    </div>
  )
} else {
  // safe: we have envs — render original provider
  root.render(
    <React.StrictMode>
      <Auth0Provider
        domain={domain}
        clientId={clientId}
        authorizationParams={{ audience, redirect_uri: window.location.origin }}
        useRefreshTokens={false}
        cacheLocation="localstorage"
      >
        <App />
      </Auth0Provider>
    </React.StrictMode>
  )
}
