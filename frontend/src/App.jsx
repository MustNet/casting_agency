// frontend/src/App.jsx
import React, { useEffect, useState } from "react";
import { useAuth0 } from "@auth0/auth0-react";
import AuthButtons from "./components/AuthButtons";
import ActorsList from "./components/ActorsList";
import MoviesList from "./components/MoviesList";

function App() {
  const { getAccessTokenSilently, isAuthenticated } = useAuth0();
  const [token, setToken] = useState(null);
  const [tokenError, setTokenError] = useState(null);

  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        if (!getAccessTokenSilently) return;
        const aud = import.meta.env.VITE_AUTH0_AUDIENCE;
        // only request audience if provided in .env, otherwise get a token without audience
        const opts = aud ? { audience: aud } : undefined;
        const t = await getAccessTokenSilently(opts).catch(() => null);
        if (mounted) setToken(t);
      } catch (err) {
        console.warn("Failed to get token", err);
        if (mounted) {
          setToken(null);
          setTokenError(err.message || String(err));
        }
      }
    })();
    return () => { mounted = false; };
  }, [getAccessTokenSilently, isAuthenticated]);

  // optional debug: allow manual debug token from localStorage
  useEffect(() => {
    if (!token) {
      const debugToken = window.localStorage.getItem("access_token");
      if (debugToken) setToken(debugToken);
    }
  }, [token]);

  return (
    <div style={{ padding: 20 }}>
      <h1>Casting Agency (Frontend)</h1>

      {tokenError && <p style={{ color: "red" }}>Token error: {tokenError}</p>}

      <AuthButtons />

      <ActorsList />

      <hr style={{ margin: "20px 0" }} />

      <MoviesList token={token} />

      <details style={{ marginTop: 20 }}>
        <summary>Debug</summary>
        <pre>token: {token ? token.slice(0, 40) + "..." : "null"}</pre>
      </details>
    </div>
  );
}

export default App;
