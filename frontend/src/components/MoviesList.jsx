// src/components/MoviesList.jsx
import React, { useEffect, useState } from "react";
import { hasPermission, getPermissionsFromToken } from "../hooks/auth";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:5000";

export default function MoviesList({ token /* optional: pass token from parent or Auth0 hook */ }) {
  const [movies, setMovies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // permissions either from token or empty
  const permissions = token ? getPermissionsFromToken(token) : [];

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        setLoading(true);
        setError(null);

        const headers = { "Content-Type": "application/json" };
        if (token) headers.Authorization = `Bearer ${token}`;

        const res = await fetch(`${API_BASE}/movies`, { headers });

        // If backend returned 401 and we have NO token, suppress the error (user not logged in)
        if (!res.ok) {
          if (res.status === 401 && !token) {
            if (!cancelled) {
              setMovies([]);
              setError(null);
            }
            return;
          }
          throw new Error(`HTTP ${res.status}`);
        }

        const data = await res.json();
        if (!cancelled) setMovies(data.movies || []);
      } catch (err) {
        console.error("fetch movies error", err);
        if (!cancelled) setError(err.message || "Error");
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [token]);

  async function createMovie(payload) {
    try {
      const res = await fetch(`${API_BASE}/movies`, {
        method: "POST",
        headers: {
          Authorization: token ? `Bearer ${token}` : "",
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setMovies((cur) => [...cur, data.movie]);
    } catch (err) {
      console.error("Create movie error", err);
      alert("Create error: " + err.message);
    }
  }

  async function updateMovie(id, payload) {
    try {
      const res = await fetch(`${API_BASE}/movies/${id}`, {
        method: "PATCH",
        headers: {
          Authorization: token ? `Bearer ${token}` : "",
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setMovies((cur) => cur.map(m => (m.id === id ? data.movie : m)));
    } catch (err) {
      console.error("Update movie error", err);
      alert("Update error: " + err.message);
    }
  }

  async function deleteMovie(id) {
    if (!confirm("Delete movie?")) return;
    try {
      const res = await fetch(`${API_BASE}/movies/${id}`, {
        method: "DELETE",
        headers: { Authorization: token ? `Bearer ${token}` : "" },
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      setMovies((cur) => cur.filter(m => m.id !== id));
    } catch (err) {
      console.error("Delete movie error", err);
      alert("Delete error: " + err.message);
    }
  }

  function openAddMovie() {
    const title = prompt("Title:");
    const release_date = prompt("Release date (YYYY-MM-DD):");
    if (!title || !release_date) return;
    createMovie({ title, release_date });
  }

  function openEditMovie(movie) {
    const title = prompt("Title:", movie.title);
    const release_date = prompt("Release date (YYYY-MM-DD):", movie.release_date);
    if (!title || !release_date) return;
    updateMovie(movie.id, { title, release_date });
  }

  return (
    <div style={{ marginTop: 18 }}>
      <h2>Movies</h2>

      {/* Add movie button (only visible if permission exists) */}
      {hasPermission(permissions, "post:movies") && (
        <button onClick={openAddMovie}>Add movie</button>
      )}

      {loading && <p>Loading...</p>}

      {/* Only show real errors (401 when not logged in is suppressed above) */}
      {error && <p style={{ color: "red" }}>{error}</p>}

      {movies.length === 0 && !loading ? <p>No movies yet</p> :
        <ul>
          {movies.map((movie) => (
            <li key={movie.id} style={{ margin: '8px 0' }}>
              <strong>{movie.title}</strong> — {movie.release_date}
              {hasPermission(permissions, "patch:movies") && (
                <button onClick={() => openEditMovie(movie)} style={{ marginLeft: 8 }}>
                  Edit
                </button>
              )}
              {hasPermission(permissions, "delete:movies") && (
                <button onClick={() => deleteMovie(movie.id)} style={{ marginLeft: 8 }}>
                  Delete
                </button>
              )}
            </li>
          ))}
        </ul>
      }
    </div>
  );
}
