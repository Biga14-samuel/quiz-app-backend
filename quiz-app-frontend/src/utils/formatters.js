export const formatDate = (dateString) => {
  if (!dateString) return "";
  const date = new Date(dateString);
  return new Intl.DateTimeFormat("fr-FR", {
    year: "numeric",
    month: "long",
    day: "numeric",
  }).format(date);
};

export const formatDateTime = (dateString) => {
  if (!dateString) return "";
  const date = new Date(dateString);
  return new Intl.DateTimeFormat("fr-FR", {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(date);
};

export const formatScore = (score) => {
  if (score === null || score === undefined) return "-";
  return `${Math.round(score)}%`;
};

export const timeAgo = (dateString) => {
  if (!dateString) return "";
  const date = new Date(dateString);
  const now = new Date();
  const seconds = Math.floor((now - date) / 1000);

  const intervals = {
    annee: 31536000,
    mois: 2592000,
    semaine: 604800,
    jour: 86400,
    heure: 3600,
    minute: 60,
  };

  for (const [name, value] of Object.entries(intervals)) {
    const interval = Math.floor(seconds / value);
    if (interval >= 1) {
      return `Il y a ${interval} ${name}${interval > 1 ? "s" : ""}`;
    }
  }

  return "A l'instant";
};

export const truncate = (text, length = 100) => {
  if (!text) return "";
  if (text.length <= length) return text;
  return `${text.substring(0, length)}...`;
};

// Compatibility helper for existing components.
export const formatPercent = (value) => {
  const numeric = Number(value || 0);
  return `${numeric.toFixed(2)}%`;
};
