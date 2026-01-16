import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

export function formatCurrency(amount) {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount);
}

export function formatDate(dateString) {
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  });
}

export function getStatusColor(status) {
  const colors = {
    paid: 'bg-emerald-100 text-emerald-700 border-emerald-200',
    pending: 'bg-amber-100 text-amber-700 border-amber-200',
    overdue: 'bg-red-100 text-red-700 border-red-200',
    active: 'bg-emerald-100 text-emerald-700 border-emerald-200',
    sold: 'bg-emerald-100 text-emerald-700 border-emerald-200',
    reserved: 'bg-amber-100 text-amber-700 border-amber-200',
    available: 'bg-stone-100 text-stone-700 border-stone-200',
    ongoing: 'bg-blue-100 text-blue-700 border-blue-200',
    completed: 'bg-emerald-100 text-emerald-700 border-emerald-200'
  };
  return colors[status.toLowerCase()] || 'bg-stone-100 text-stone-700 border-stone-200';
}
