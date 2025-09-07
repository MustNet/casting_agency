// small helpers for permission checks and decoding JWT payload
export function hasPermission(permissions, perm) {
  if (!permissions || !Array.isArray(permissions)) return false;
  return permissions.includes(perm);
}

// decode JWT payload (base64url) and return parsed JSON (or {})
export function getPayloadFromToken(token) {
  if (!token) return {};
  try {
    const parts = token.split('.');
    if (parts.length !== 3) return {};
    let payload = parts[1]
      .replace(/-/g, '+')
      .replace(/_/g, '/');
    // padding
    switch (payload.length % 4) {
      case 2: payload += '=='; break;
      case 3: payload += '='; break;
      case 0: break;
      default: payload += '=';
    }
    const json = atob(payload);
    return JSON.parse(json);
  } catch (e) {
    // decode failed
    console.warn("decode token payload failed", e);
    return {};
  }
}

export function getPermissionsFromToken(token) {
  const p = getPayloadFromToken(token);
  // Auth0 puts RBAC permissions into either "permissions" or "scope" (space separated)
  if (Array.isArray(p.permissions)) return p.permissions;
  if (typeof p.scope === 'string') return p.scope.split(' ').filter(Boolean);
  return [];
}
