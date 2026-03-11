export function validatePAN(pan) {
  const regex = /^[A-Z]{5}[0-9]{4}[A-Z]{1}$/;
  return regex.test(pan);
}

export function calculateEMI(income) {
  const monthly = income / 12;
  return Math.round(monthly * 0.35);
}

export function cachePersona(key, persona) {
  localStorage.setItem(key, JSON.stringify(persona));
}

export function getCachedPersona(key) {
  const data = localStorage.getItem(key);
  if (!data) return null;
  return JSON.parse(data);
}
