export function isValidEmail(email) {
  if (!email) return false;
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(email).trim());
}

export function validateLeadInput(form) {
  const errors = {};
  if (!form.lead_origin || !String(form.lead_origin).trim()) {
    errors.lead_origin = 'Lead origin is required.';
  }
  if (form.total_visits !== '' && form.total_visits !== undefined && Number(form.total_visits) < 0) {
    errors.total_visits = 'Total visits cannot be negative.';
  }
  if (
    form.total_time_spent_on_website !== '' &&
    form.total_time_spent_on_website !== undefined &&
    Number(form.total_time_spent_on_website) < 0
  ) {
    errors.total_time_spent_on_website = 'Time spent cannot be negative.';
  }
  return errors;
}

export function validatePassword(password) {
  return typeof password === 'string' && password.length >= 8;
}
