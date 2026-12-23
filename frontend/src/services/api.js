import axios from 'axios'

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('flowpilot_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function formatApiError(err) {
  return err?.response?.data?.detail || err?.message || 'An unexpected error occurred.'
}

export function formatINR(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '₹0'
  const num = Number(value)
  if (Math.abs(num) >= 10000000) return `₹${(num / 10000000).toFixed(2)} Cr`
  if (Math.abs(num) >= 100000) return `₹${(num / 100000).toFixed(2)} L`
  return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(num)
}

export default api
