// src/components/ActorsList.jsx
import React, { useEffect, useState } from 'react';
import { useAuth0 } from '@auth0/auth0-react';
import usePermissions from '../hooks/usePermissions'; // du hast diesen Hook schon

export default function ActorsList() {
  const [actors, setActors] = useState([]);
  const [loadingActors, setLoadingActors] = useState(false);
  const { getAccessTokenSilently } = useAuth0();
  const { permissions, loading: permsLoading, hasPermission } = usePermissions(getAccessTokenSilently);

  // env name unified:
  const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:5000';

  useEffect(() => {
    let cancelled = false;
    const load = async () => {
      try {
        setLoadingActors(true);
        const token = await getAccessTokenSilently().catch(() => null);
        const headers = token ? { Authorization: `Bearer ${token}` } : {};
        const res = await fetch(`${API_BASE}/actors`, { headers });
        if (!res.ok) {
          console.error('Failed to load actors', res.status);
          setActors([]);
          return;
        }
        const data = await res.json();
        if (!cancelled) setActors(data.actors || []);
      } catch (err) {
        console.error('Error loading actors', err);
        if (!cancelled) setActors([]);
      } finally {
        if (!cancelled) setLoadingActors(false);
      }
    };
    load();
    return () => { cancelled = true; };
  }, [getAccessTokenSilently, API_BASE]);

  const canCreate = hasPermission('post:actors');
  const canEdit = hasPermission('patch:actors');
  const canDelete = hasPermission('delete:actors');

  const createActor = async () => {
    const name = prompt('Name:');
    if (!name) return;
    const age = Number(prompt('Age:') || 0);
    const gender = prompt('Gender:') || '';
    try {
      const token = await getAccessTokenSilently();
      const res = await fetch(`${API_BASE}/actors`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({ name, age, gender })
      });
      if (!res.ok) {
        alert('Create failed: ' + res.status);
        return;
      }
      const data = await res.json();
      setActors((a) => [data.actor, ...a]);
    } catch (err) {
      console.error('Create error', err);
      alert('Create error');
    }
  };

  const deleteActor = async (id) => {
    if (!confirm('Delete actor?')) return;
    try {
      const token = await getAccessTokenSilently();
      const res = await fetch(`${API_BASE}/actors/${id}`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` }
      });
      if (!res.ok) {
        alert('Delete failed: ' + res.status);
        return;
      }
      setActors((a) => a.filter(x => x.id !== id));
    } catch (err) {
      console.error('Delete error', err);
      alert('Delete error');
    }
  };

  return (
    <div style={{ marginTop: 18 }}>
      <h2>Actors</h2>

      {permsLoading && <p>Checking permissions…</p>}

      {canCreate && <button onClick={createActor}>Add actor</button>}

      {loadingActors ? <p>Loading actors…</p> :
        actors.length === 0 ? <p>No actors yet</p> :
          <ul>
            {actors.map(a => (
              <li key={a.id} style={{ margin: '8px 0' }}>
                <strong>{a.name}</strong> — {a.age} — {a.gender}
                {canEdit && <button style={{ marginLeft: 8 }} onClick={() => {
                  // quick edit UI (prompt). For production use a proper modal.
                  const newName = prompt('Name:', a.name);
                  const newAge = Number(prompt('Age:', a.age) || a.age);
                  const newGender = prompt('Gender:', a.gender);
                  if (newName == null) return;
                  (async () => {
                    try {
                      const token = await getAccessTokenSilently();
                      const res = await fetch(`${API_BASE}/actors/${a.id}`, {
                        method: 'PATCH',
                        headers: {
                          'Content-Type': 'application/json',
                          Authorization: `Bearer ${token}`
                        },
                        body: JSON.stringify({ name: newName, age: newAge, gender: newGender })
                      });
                      if (!res.ok) {
                        alert('Update failed: ' + res.status);
                        return;
                      }
                      const data = await res.json();
                      setActors(cur => cur.map(x => x.id === a.id ? data.actor : x));
                    } catch (err) {
                      console.error('Update actor error', err);
                      alert('Update error');
                    }
                  })();
                }}>Edit</button>}
                {canDelete && <button style={{ marginLeft: 8 }} onClick={() => deleteActor(a.id)}>Delete</button>}
              </li>
            ))}
          </ul>
      }

      <details style={{ marginTop: 12 }}>
        <summary>Debug permissions</summary>
        <pre>{JSON.stringify(permissions, null, 2)}</pre>
      </details>
    </div>
  );
}
