import axios, { AxiosInstance, AxiosError } from 'axios'

export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  message?: string
  error?: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: {
    id: number
    email: string
    name: string
    is_active: boolean
    created_at: string
  }
}

export interface MagicLinkRequest {
  email: string
}

export interface VerifyMagicLinkRequest {
  token: string
}

export interface SearchRequest {
  query: string
  limit?: number
  offset?: number
}

export interface SearchResult {
  id: string
  title: string
  description: string
  url: string
  relevance_score: number
}

export interface Task {
  id: string
  status: string
  result?: any
  error?: string
  created_at: string
  updated_at: string
}

class ApiService {
  private api: AxiosInstance
  private baseURL: string

  constructor() {
    this.baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

    this.api = axios.create({
      baseURL: this.baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    this.setupInterceptors()
  }

  private setupInterceptors() {
    // Request interceptor to add auth token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor for error handling
    this.api.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('auth_token')
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  // Auth endpoints
  async sendMagicLink(email: string): Promise<ApiResponse> {
    const response = await this.api.post('/v1/auth/send-magic-link', { email })
    return response.data
  }

  async verifyMagicLink(token: string): Promise<ApiResponse<AuthResponse>> {
    const response = await this.api.post('/v1/auth/verify-magic-link', { token })
    return response.data
  }

  async getCurrentUser(): Promise<ApiResponse<AuthResponse['user']>> {
    const response = await this.api.get('/v1/auth/me')
    return response.data
  }

  // Search endpoints
  async search(query: string, limit = 10, offset = 0): Promise<ApiResponse<SearchResult[]>> {
    const response = await this.api.post('/v1/search', {
      query,
      limit,
      offset
    })
    return response.data
  }

  async getSearchHistory(): Promise<ApiResponse<any[]>> {
    const response = await this.api.get('/v1/search/history')
    return response.data
  }

  // Task endpoints
  async getTask(taskId: string): Promise<ApiResponse<Task>> {
    const response = await this.api.get(`/v1/tasks/${taskId}`)
    return response.data
  }

  async getUserTasks(): Promise<ApiResponse<Task[]>> {
    const response = await this.api.get('/v1/tasks')
    return response.data
  }

  // SSE connection for real-time updates
  createEventSource(endpoint: string): EventSource {
    const token = localStorage.getItem('auth_token')
    const url = `${this.baseURL}${endpoint}${endpoint.includes('?') ? '&' : '?'}token=${token}`
    return new EventSource(url)
  }
}

export const apiService = new ApiService()
export default apiService